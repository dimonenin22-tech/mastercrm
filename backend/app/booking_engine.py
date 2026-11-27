import asyncio
import html
import logging
import os
import re
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any, Optional

import pytz
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import settings
from app.models import (
    Appointment,
    AppointmentHistory,
    Client,
    Master,
    Schedule,
    ScheduleException,
    Service,
    ServiceResource,
    StudioSetting,
    utc_now,
)

logger = logging.getLogger(__name__)
booking_lock = asyncio.Lock()


def time_to_minutes(t_str: str) -> int:
    try:
        clean = (t_str or "").strip()
        if ":" not in clean and clean.isdigit():
            clean = f"{int(clean):02d}:00"
        h, m = map(int, clean.split(":"))
        return h * 60 + m
    except Exception:
        return 0


def format_time_str(t_str: str) -> str:
    clean = (t_str or "").strip()
    if clean and clean.isdigit() and len(clean) <= 2:
        return f"{int(clean):02d}:00"
    return clean


def calculate_end_time(start_str: str, duration_minutes: int) -> str:
    try:
        clean = format_time_str(start_str)
        parts = clean.split(":")
        start_dt = datetime(2026, 1, 1, int(parts[0]), int(parts[1]))
        end_dt = start_dt + timedelta(minutes=duration_minutes)
        return end_dt.strftime("%H:%M")
    except Exception:
        return "10:00"


def normalize_phone(raw_phone: str) -> str:
    raw = (raw_phone or "").strip()
    digits = re.sub(r"[^\d]", "", raw)
    if not digits:
        return raw
    if digits.startswith("380") and len(digits) == 12:
        return f"+{digits}"
    if digits.startswith("0") and len(digits) == 10:
        return f"+38{digits}"
    if len(digits) == 9:
        return f"+380{digits}"
    if raw.startswith("+"):
        return f"+{digits}"
    return digits


async def get_studio_settings_map(db: AsyncSession) -> dict[str, str]:
    res = await db.execute(select(StudioSetting).where(StudioSetting.deleted.is_(False)))
    return {s.key: s.value for s in res.scalars().all()}


async def get_primary_master(db: AsyncSession, master_id: Optional[str] = None) -> Optional[Master]:
    if master_id:
        m = await db.get(Master, master_id)
        if m and not m.deleted and m.is_active:
            return m
    res = await db.execute(
        select(Master)
        .where(Master.is_active.is_(True), Master.deleted.is_(False))
        .order_by(Master.role.desc(), Master.created_at.asc())
    )
    return res.scalars().first()


async def resolve_or_create_client(
    db: AsyncSession,
    first_name: str,
    phone: str,
    tg_id: Optional[int] = None,
    notes: str = "",
) -> Client:
    raw_phone = (phone or "").strip()
    norm_phone = normalize_phone(raw_phone)
    phone_candidates = [p for p in {raw_phone, norm_phone, norm_phone.lstrip("+")} if p]

    filters = []
    if tg_id:
        filters.append(Client.telegram_id == tg_id)
    if phone_candidates:
        filters.append(Client.phone.in_(phone_candidates))

    client = None
    if filters:
        stmt = select(Client).where(or_(*filters), Client.deleted.is_(False))
        client = (await db.execute(stmt)).scalars().first()

    clean_name = (first_name or "Клієнт").strip() or "Клієнт"
    final_phone = norm_phone or raw_phone

    if not client:
        client = Client(
            telegram_id=tg_id if tg_id else None,
            first_name=clean_name,
            phone=final_phone,
            notes=notes or "",
        )
        db.add(client)
        await db.flush()
    else:
        changed = False
        if tg_id and not client.telegram_id:
            client.telegram_id = tg_id
            changed = True
        if clean_name and clean_name != "Клієнт" and (not client.first_name or client.first_name == "Клієнт"):
            client.first_name = clean_name
            changed = True
        if final_phone and not client.phone:
            client.phone = final_phone
            changed = True
        if changed:
            client.mark_updated()

    return client


async def compute_available_slots(
    db: AsyncSession,
    service_id: str,
    date_str: str,
    master_id: Optional[str] = None,
) -> tuple[str, list[str], Optional[Service], Optional[Master]]:
    srv = await db.get(Service, service_id)
    if not srv or srv.deleted:
        return master_id or "m-01", [], None, None

    master = await get_primary_master(db, master_id)
    if not master:
        return master_id or "m-01", [], srv, None

    m_id = master.id

    # 1. Schedule & ScheduleException check
    exc_stmt = select(ScheduleException).where(
        ScheduleException.master_id == m_id,
        ScheduleException.date == date_str,
        ScheduleException.deleted.is_(False),
    )
    sched_exc = (await db.execute(exc_stmt)).scalar_one_or_none()
    if sched_exc and sched_exc.is_day_off:
        return m_id, [], srv, master

    day_start = 9 * 60
    day_end = 19 * 60
    slot_step = 30

    if sched_exc and sched_exc.start_time and sched_exc.end_time:
        day_start = time_to_minutes(sched_exc.start_time)
        day_end = time_to_minutes(sched_exc.end_time)
    else:
        try:
            weekday = datetime.strptime(date_str, "%Y-%m-%d").weekday()
            sched_stmt = select(Schedule).where(
                Schedule.master_id == m_id,
                Schedule.day_of_week == weekday,
                Schedule.deleted.is_(False),
            )
            sched = (await db.execute(sched_stmt)).scalar_one_or_none()
            if sched:
                if not sched.is_working_day:
                    return m_id, [], srv, master
                day_start = time_to_minutes(sched.start_time)
                day_end = time_to_minutes(sched.end_time)
                slot_step = sched.slot_step_minutes or 30
        except Exception:
            pass

    # 2. Query existing appointments for this master and date (with buffer)
    stmt = (
        select(Appointment)
        .options(selectinload(Appointment.service))
        .where(
            Appointment.master_id == m_id,
            Appointment.date == date_str,
            Appointment.deleted.is_(False),
            Appointment.status.notin_(["CANCELLED_BY_CLIENT", "CANCELLED_BY_MASTER"]),
        )
    )
    existing = (await db.execute(stmt)).scalars().all()

    occupied_intervals: list[tuple[int, int]] = []
    for apt in existing:
        if apt.start_time == "За домовленістю":
            continue
        s_min = time_to_minutes(apt.start_time)
        buf = apt.service.buffer_minutes if apt.service else 0
        e_min = time_to_minutes(apt.end_time) + buf
        occupied_intervals.append((s_min, e_min))

    # 3. SharedResource checks in STUDIO mode
    st_map = await get_studio_settings_map(db)
    is_studio_mode = st_map.get("app_mode", "SOLO") == "STUDIO"
    shared_resource_max = 999
    shared_service_ids: list[str] = []

    if is_studio_mode:
        sr_stmt = (
            select(ServiceResource)
            .options(selectinload(ServiceResource.resource))
            .where(ServiceResource.service_id == service_id, ServiceResource.deleted.is_(False))
        )
        sr = (await db.execute(sr_stmt)).scalar_one_or_none()
        if sr and sr.resource and not sr.resource.deleted:
            shared_resource_max = sr.resource.quantity
            all_sr_stmt = select(ServiceResource.service_id).where(
                ServiceResource.resource_id == sr.resource_id,
                ServiceResource.deleted.is_(False),
            )
            shared_service_ids = list((await db.execute(all_sr_stmt)).scalars().all())

    resource_occupied_intervals: list[tuple[int, int]] = []
    if shared_service_ids and shared_resource_max < 999:
        all_m_stmt = select(Appointment).where(
            Appointment.service_id.in_(shared_service_ids),
            Appointment.date == date_str,
            Appointment.deleted.is_(False),
            Appointment.status.notin_(["CANCELLED_BY_CLIENT", "CANCELLED_BY_MASTER"]),
            Appointment.start_time != "За домовленістю",
        )
        for a in (await db.execute(all_m_stmt)).scalars().all():
            resource_occupied_intervals.append((time_to_minutes(a.start_time), time_to_minutes(a.end_time)))

    # 4. Generate available slots
    available_slots: list[str] = []
    current_min = day_start
    kyiv_tz = pytz.timezone(settings.TIMEZONE)
    now_kyiv = datetime.now(kyiv_tz)
    is_today = date_str == now_kyiv.strftime("%Y-%m-%d")
    now_minutes = now_kyiv.hour * 60 + now_kyiv.minute
    duration_with_buffer = srv.duration_minutes + srv.buffer_minutes

    while current_min + srv.duration_minutes <= day_end:
        if is_today and current_min <= now_minutes + 5:
            current_min += slot_step
            continue

        slot_start = current_min
        slot_end = current_min + duration_with_buffer

        conflict = any(slot_start < apt_end and slot_end > apt_start for apt_start, apt_end in occupied_intervals)

        if not conflict and shared_service_ids and shared_resource_max < 999:
            concurrent = sum(1 for r_s, r_e in resource_occupied_intervals if slot_start < r_e and slot_end > r_s)
            if concurrent >= shared_resource_max:
                conflict = True

        if not conflict:
            available_slots.append(f"{current_min // 60:02d}:{current_min % 60:02d}")

        current_min += slot_step

    return m_id, available_slots, srv, master


async def check_slot_conflict(
    db: AsyncSession,
    master_id: str,
    service: Service,
    date_str: str,
    start_time: str,
    end_time: str,
    exclude_apt_id: Optional[str] = None,
) -> Optional[str]:
    if start_time == "За домовленістю":
        return None

    slot_s = time_to_minutes(start_time)
    slot_e = time_to_minutes(end_time) + service.buffer_minutes

    stmt_conflict = (
        select(Appointment)
        .options(selectinload(Appointment.service))
        .where(
            Appointment.master_id == master_id,
            Appointment.date == date_str,
            Appointment.deleted.is_(False),
            Appointment.status.notin_(["CANCELLED_BY_CLIENT", "CANCELLED_BY_MASTER"]),
            Appointment.start_time != "За домовленістю",
        )
    )
    if exclude_apt_id:
        stmt_conflict = stmt_conflict.where(Appointment.id != exclude_apt_id)

    for ex in (await db.execute(stmt_conflict)).scalars().all():
        ex_s = time_to_minutes(ex.start_time)
        ex_buf = ex.service.buffer_minutes if ex.service else 0
        ex_e = time_to_minutes(ex.end_time) + ex_buf
        if slot_s < ex_e and slot_e > ex_s:
            return "Вибраний час уже зайнятий іншим клієнтом"

    st_map = await get_studio_settings_map(db)
    if st_map.get("app_mode", "SOLO") == "STUDIO":
        sr_stmt = (
            select(ServiceResource)
            .options(selectinload(ServiceResource.resource))
            .where(ServiceResource.service_id == service.id, ServiceResource.deleted.is_(False))
        )
        sr = (await db.execute(sr_stmt)).scalar_one_or_none()
        if sr and sr.resource and not sr.resource.deleted:
            shared_resource_max = sr.resource.quantity
            all_sr_stmt = select(ServiceResource.service_id).where(
                ServiceResource.resource_id == sr.resource_id,
                ServiceResource.deleted.is_(False),
            )
            shared_service_ids = list((await db.execute(all_sr_stmt)).scalars().all())
            if shared_service_ids:
                all_m_stmt = select(Appointment).where(
                    Appointment.service_id.in_(shared_service_ids),
                    Appointment.date == date_str,
                    Appointment.deleted.is_(False),
                    Appointment.status.notin_(["CANCELLED_BY_CLIENT", "CANCELLED_BY_MASTER"]),
                    Appointment.start_time != "За домовленістю",
                )
                concurrent_count = 0
                for a in (await db.execute(all_m_stmt)).scalars().all():
                    if exclude_apt_id and a.id == exclude_apt_id:
                        continue
                    a_s = time_to_minutes(a.start_time)
                    a_e = time_to_minutes(a.end_time)
                    if slot_s < a_e and slot_e > a_s:
                        concurrent_count += 1
                if concurrent_count >= shared_resource_max:
                    return f"Спільне обладнання «{sr.resource.name}» повністю зайняте на цей час"

    return None


def compute_deposit_requirement(st_map: dict[str, str], client: Optional[Client]) -> tuple[bool, Decimal]:
    deposit_mode = st_map.get("deposit_mode", "NONE")
    if st_map.get("deposit_required", "false").lower() == "true":
        deposit_mode = "ALL"

    is_first_time = (client.total_visits or 0) == 0 if client else True
    if deposit_mode == "ALL":
        deposit_required = True
    elif deposit_mode == "FIRST_TIME":
        deposit_required = is_first_time
    else:
        deposit_required = False

    deposit_val = Decimal(st_map.get("deposit_amount", "200.00")) if deposit_required else Decimal("0.00")

    if client and client.is_blacklisted:
        deposit_required = True
        if deposit_val <= Decimal("0.00"):
            deposit_val = Decimal(st_map.get("deposit_amount", "200.00"))

    return deposit_required, deposit_val


async def collect_master_chat_ids(db: AsyncSession, primary_master_id: str, st_map: dict[str, str]) -> set[int]:
    recipients: set[int] = set()
    master = await db.get(Master, primary_master_id)
    if master and master.telegram_chat_id:
        recipients.add(int(master.telegram_chat_id))

    all_masters = (await db.execute(select(Master).where(Master.is_active.is_(True), Master.deleted.is_(False)))).scalars().all()
    for m in all_masters:
        if m.telegram_chat_id:
            recipients.add(int(m.telegram_chat_id))

    env_ids = os.getenv("MASTER_CHAT_ID", "").split(",")
    for eid in env_ids:
        eid = eid.strip()
        if eid.lstrip("-").isdigit():
            recipients.add(int(eid))

    db_chat_id = st_map.get("master_chat_id", "").strip()
    if db_chat_id.lstrip("-").isdigit():
        recipients.add(int(db_chat_id))

    return recipients


async def notify_masters_new_booking(
    db: AsyncSession,
    apt: Appointment,
    client: Client,
    service_title: str,
    st_map: dict[str, str],
    source_label: str = "Telegram-бот",
) -> None:
    if st_map.get("notify_master_telegram", "true").lower() == "false":
        return

    try:
        from app.bot.bot_instance import bot
        from app.bot.keyboards import get_master_notification_keyboard
    except Exception:
        return

    if not bot:
        return

    recipients = await collect_master_chat_ids(db, apt.master_id, st_map)
    if not recipients:
        return

    m_notice = (
        f"🔔 <b>Новий онлайн-запис ({html.escape(source_label)})!</b>\n\n"
        f"👤 Клієнт: <b>{html.escape(client.first_name)}</b> ({html.escape(client.phone)})\n"
        f"📅 Дата: <b>{html.escape(apt.date)}</b>\n"
        f"⏰ Час: <b>{html.escape(apt.start_time)} - {html.escape(apt.end_time)}</b>\n"
        f"💅 Послуга: <b>{html.escape(service_title)}</b>\n"
        f"💰 Сума: <b>{int(apt.total_price)} грн</b>"
    )
    if apt.deposit_amount > Decimal("0.00"):
        m_notice += f"\n💳 Завдаток: <b>{int(apt.deposit_amount)} грн</b>"
    if apt.receipt_photo_url:
        m_notice += "\n🧾 <i>Клієнт уже прикріпив скріншот оплати (доступний у додатку).</i>"
    if client.is_blacklisted:
        m_notice += "\n⚠️ <i>Клієнт у чорному списку (No-Show).</i>"

    for chat_id in recipients:
        try:
            await bot.send_message(
                chat_id=chat_id,
                text=m_notice,
                reply_markup=get_master_notification_keyboard(apt.id),
                parse_mode="HTML",
            )
        except Exception as ex:
            logger.warning("Could not notify master chat %s: %s", chat_id, ex)
