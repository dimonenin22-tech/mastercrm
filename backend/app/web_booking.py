import html
import json
from typing import Any


def render_booking_website_html(
    studio_name: str,
    address: str,
    phone: str,
    instagram: str,
    bot_username: str,
    master_name: str,
    specialization: str,
    categories_data: list[dict[str, Any]],
    services_data: list[dict[str, Any]],
    reviews_data: list[dict[str, Any]],
    deposit_mode: str,
    deposit_amount: str,
    card_details: str,
    jar_link: str,
    today_str: str,
) -> str:
    safe_studio = html.escape(studio_name or "JuNail Studio")
    safe_addr = html.escape(address or "")
    safe_phone = html.escape(phone or "")
    safe_insta = html.escape(instagram or "")
    insta_handle = (instagram or "").lstrip("@").strip()
    clean_bot = (bot_username or "").lstrip("@").strip()
    bot_url = f"https://t.me/{clean_bot}" if clean_bot else ""
    qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=160x160&data={bot_url}" if bot_url else ""

    safe_master = html.escape(master_name or "Майстер манікюру")
    safe_spec = html.escape(specialization or "Приватний майстер манікюру та педикюру")

    state_payload = {
        "studioName": studio_name,
        "masterName": master_name,
        "today": today_str,
        "botUrl": bot_url,
        "depositMode": deposit_mode,
        "depositAmount": deposit_amount,
        "cardDetails": card_details,
        "jarLink": jar_link,
        "categories": categories_data,
        "services": services_data,
    }
    json_state = json.dumps(state_payload, ensure_ascii=False).replace("</", "<\\/")

    # Build category switcher buttons
    cat_buttons_html = '<button type="button" class="tab-btn is-active" data-cat="ALL">Усі послуги</button>\n'
    for c in categories_data:
        cat_buttons_html += f'<button type="button" class="tab-btn" data-cat="{html.escape(c["id"])}">{html.escape(c["name"])}</button>\n'

    # Build service rows (no emojis as icons, crisp tabular numbers)
    services_rows_html = ""
    for s in services_data:
        cat_id_attr = html.escape(str(s.get("category_id", "")))
        cat_name = html.escape(str(s.get("category_name", "")))
        s_id = html.escape(str(s["id"]))
        s_title = html.escape(str(s["title"]))
        s_dur = int(s.get("duration_minutes", 60))
        s_price = int(float(s.get("price", 0)))
        services_rows_html += f"""
        <article class="srv-row" data-category="{cat_id_attr}">
            <div class="srv-row__main">
                <h3 class="srv-row__title">{s_title}</h3>
                <span class="srv-row__meta">{cat_name}</span>
            </div>
            <div class="srv-row__right">
                <span class="srv-row__dur num">{s_dur}&nbsp;хв</span>
                <span class="srv-row__price num">{s_price}&nbsp;грн</span>
                <button type="button" class="btn btn--quiet srv-pick" data-service-id="{s_id}">Обрати</button>
            </div>
        </article>
        """

    if not services_rows_html:
        services_rows_html = '<p class="empty-msg">Список послуг оновлюється. Звʼяжіться з майстром напряму.</p>'

    # Build reviews grid
    reviews_html = ""
    if reviews_data:
        for r in reviews_data:
            c_name = html.escape(str(r.get("client_name") or "Клієнтка"))
            s_title = html.escape(str(r.get("service_title") or "Манікюр"))
            rating_val = int(r.get("rating", 5))
            comment = html.escape(str(r.get("comment") or ""))
            if not comment:
                continue
            reviews_html += f"""
            <article class="rev-item">
                <div class="rev-item__top">
                    <span class="rev-item__author">{c_name}</span>
                    <span class="rev-item__score num">{rating_val}/5</span>
                </div>
                <p class="rev-item__service">{s_title}</p>
                <p class="rev-item__text">«{comment}»</p>
            </article>
            """
    if not reviews_html:
        reviews_html = '<p class="empty-msg">Перші опубліковані відгуки зʼявляться після завершених візитів.</p>'

    tg_hero_link = f'<a class="link" href="{html.escape(bot_url)}" target="_blank" rel="noopener">Або записатися в Telegram</a>' if bot_url else ""
    tg_contact_block = ""
    if bot_url:
        tg_contact_block = f"""
        <div class="contact-qr">
            <img src="{html.escape(qr_url)}" width="136" height="136" alt="QR-код для Telegram-бота {safe_studio}" loading="lazy">
            <div>
                <p class="contact-label">Telegram-помічник</p>
                <p class="contact-sub">Нагадування за 24 год і 2 год, перегляд ваших записів та лист очікування.</p>
                <a class="link" href="{html.escape(bot_url)}" target="_blank" rel="noopener">Відкрити @{html.escape(clean_bot)}</a>
            </div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{safe_studio}: Онлайн-запис до майстра манікюру</title>
    <meta name="description" content="Прямий онлайн-запис на манікюр та педикюр до приватного майстра {safe_master}. Вільні вікна в реальному часі.">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Manrope:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        /* Hallmark · v2.0.0 · genre: editorial · theme: warm-linen · hero: Stage · nav: edge-aligned · footer: colophon */
        /* Hallmark · pre-emit critique: P5 H5 E5 S5 R5 V4 · cut hero photo placeholders so the real live booking workbench leads directly */
        :root {{
            --color-paper: oklch(96.5% 0.011 75);
            --color-paper-2: oklch(93.2% 0.015 74);
            --color-paper-3: oklch(89.5% 0.018 72);
            --color-surface: oklch(99.2% 0.004 75);
            --color-ink: oklch(20% 0.014 48);
            --color-ink-2: oklch(35% 0.014 48);
            --color-muted: oklch(49% 0.014 54);
            --color-rule: oklch(84% 0.016 70);
            --color-rule-strong: oklch(26% 0.014 48);
            --color-accent: oklch(47% 0.135 6);
            --color-accent-hover: oklch(40% 0.14 6);
            --color-accent-ink: oklch(98% 0.008 75);
            --color-accent-soft: oklch(94.5% 0.025 8);
            --color-focus: oklch(47% 0.14 6);
            --color-ok: oklch(46% 0.12 152);
            --color-ok-soft: oklch(94% 0.03 152);
            --color-err: oklch(49% 0.17 24);
            --color-err-soft: oklch(94% 0.035 24);

            --font-display: "Cormorant Garamond", Georgia, serif;
            --font-body: "Manrope", system-ui, -apple-system, sans-serif;
            --font-mono: "JetBrains Mono", ui-monospace, monospace;

            --space-2xs: 4px;
            --space-xs: 8px;
            --space-sm: 12px;
            --space-md: 16px;
            --space-lg: 24px;
            --space-xl: 40px;
            --space-2xl: 64px;
            --space-3xl: 96px;

            --container-max: 1240px;
            --gutter: clamp(16px, 4vw, 48px);
            --radius-sm: 6px;
            --radius-md: 10px;
            --radius-lg: 14px;

            --ease-out: cubic-bezier(0.22, 1, 0.36, 1);
            --dur-micro: 120ms;
            --dur-short: 200ms;
        }}

        *, *::before, *::after {{
            box-sizing: border-box;
        }}

        html {{
            overflow-x: clip;
            scroll-behavior: smooth;
            scroll-padding-top: 84px;
            scrollbar-color: var(--color-rule-strong) var(--color-paper);
        }}

        body {{
            margin: 0;
            overflow-x: clip;
            background-color: var(--color-paper);
            color: var(--color-ink);
            caret-color: var(--color-accent);
            font-family: var(--font-body);
            font-size: 16px;
            line-height: 1.55;
            -webkit-font-smoothing: antialiased;
        }}

        ::selection {{
            background-color: var(--color-accent-soft);
            color: var(--color-ink);
        }}

        h1, h2, h3 {{
            margin: 0;
            font-family: var(--font-display);
            font-weight: 500;
            color: var(--color-ink);
            overflow-wrap: break-word;
            min-width: 0;
            text-wrap: balance;
        }}

        p {{
            margin: 0;
            text-wrap: pretty;
        }}

        a {{
            color: inherit;
        }}

        :focus-visible {{
            outline: 2px solid var(--color-focus);
            outline-offset: 2px;
        }}

        .num {{
            font-family: var(--font-mono);
            font-variant-numeric: tabular-nums;
        }}

        .container {{
            max-width: var(--container-max);
            margin-inline: auto;
            padding-inline: var(--gutter);
        }}

        /* Nav */
        .site-nav {{
            position: sticky;
            top: 0;
            z-index: 300;
            background-color: var(--color-paper);
            border-bottom: 1px solid var(--color-rule);
        }}

        .site-nav__inner {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: var(--space-md);
            min-height: 68px;
        }}

        .wordmark {{
            font-family: var(--font-display);
            font-size: 24px;
            font-weight: 600;
            text-decoration: none;
            letter-spacing: -0.01em;
            white-space: nowrap;
        }}

        .nav-links {{
            display: flex;
            align-items: center;
            gap: var(--space-lg);
        }}

        .nav-links a {{
            text-decoration: none;
            font-size: 15px;
            font-weight: 500;
            color: var(--color-ink-2);
            white-space: nowrap;
            transition: color var(--dur-micro) var(--ease-out);
        }}

        .nav-links a:hover {{
            color: var(--color-accent);
        }}

        @media (max-width: 720px) {{
            .nav-links {{
                display: none;
            }}
        }}

        /* Buttons & Links */
        .btn {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: var(--space-xs);
            min-height: 46px;
            padding: 0 var(--space-lg);
            border: 1px solid var(--color-accent);
            border-radius: var(--radius-sm);
            background-color: var(--color-accent);
            color: var(--color-accent-ink);
            font-family: var(--font-body);
            font-size: 15px;
            font-weight: 500;
            text-decoration: none;
            white-space: nowrap;
            cursor: pointer;
            transition: background-color var(--dur-short) var(--ease-out), border-color var(--dur-short) var(--ease-out), transform var(--dur-micro) var(--ease-out);
        }}

        .btn:hover {{
            background-color: var(--color-accent-hover);
            border-color: var(--color-accent-hover);
        }}

        .btn:active {{
            transform: translateY(1px);
        }}

        .btn:disabled {{
            opacity: 0.55;
            cursor: not-allowed;
            transform: none;
        }}

        .btn--quiet {{
            background-color: transparent;
            color: var(--color-ink);
            border-color: var(--color-rule-strong);
            min-height: 40px;
            padding: 0 var(--space-md);
            font-size: 14px;
        }}

        .btn--quiet:hover {{
            background-color: var(--color-paper-2);
            border-color: var(--color-ink);
        }}

        .btn--nav {{
            min-height: 40px;
            padding: 0 var(--space-md);
            font-size: 14px;
        }}

        .link {{
            font-weight: 500;
            font-size: 15px;
            padding-bottom: 2px;
            border-bottom: 1.5px solid var(--color-ink);
            text-decoration: none;
            transition: border-color var(--dur-short) var(--ease-out), color var(--dur-short) var(--ease-out);
        }}

        .link:hover {{
            color: var(--color-accent);
            border-color: var(--color-accent);
        }}

        /* Hero */
        .hero {{
            padding-block: var(--space-2xl) var(--space-2xl);
            border-bottom: 1px solid var(--color-rule);
        }}

        .hero__grid {{
            display: grid;
            grid-template-columns: minmax(0, 7fr) minmax(0, 5fr);
            gap: var(--space-2xl);
            align-items: center;
        }}

        @media (max-width: 900px) {{
            .hero__grid {{
                grid-template-columns: minmax(0, 1fr);
                gap: var(--space-xl);
            }}
        }}

        .hero__title {{
            font-size: clamp(40px, 5.4vw, 68px);
            line-height: 1.02;
            letter-spacing: -0.02em;
            max-width: 16ch;
        }}

        .hero__lead {{
            margin-top: var(--space-lg);
            font-size: clamp(17px, 1.5vw, 20px);
            line-height: 1.5;
            color: var(--color-ink-2);
            max-width: 46ch;
        }}

        .hero__actions {{
            margin-top: var(--space-xl);
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: var(--space-lg);
        }}

        .hero__sheet {{
            background-color: var(--color-surface);
            border: 1px solid var(--color-rule);
            border-radius: var(--radius-md);
            padding: var(--space-lg);
        }}

        .sheet-row {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: var(--space-md);
            padding-block: var(--space-sm);
            border-bottom: 1px solid var(--color-rule);
        }}

        .sheet-row:first-child {{
            padding-top: 0;
        }}

        .sheet-row:last-child {{
            border-bottom: 0;
            padding-bottom: 0;
        }}

        .sheet-label {{
            font-size: 14px;
            color: var(--color-muted);
        }}

        .sheet-val {{
            font-size: 15px;
            font-weight: 500;
            text-align: right;
        }}

        /* Sections */
        .section {{
            padding-block: var(--space-3xl);
        }}

        .section--band {{
            background-color: var(--color-paper-2);
            border-top: 1px solid var(--color-rule);
            border-bottom: 1px solid var(--color-rule);
        }}

        .section-head {{
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: flex-end;
            gap: var(--space-md);
            margin-bottom: var(--space-xl);
        }}

        .section-head h2 {{
            font-size: clamp(32px, 3.6vw, 48px);
            line-height: 1.08;
        }}

        .section-head p {{
            font-size: 16px;
            color: var(--color-ink-2);
            max-width: 48ch;
        }}

        /* Category tabs */
        .tabs {{
            display: flex;
            flex-wrap: wrap;
            gap: var(--space-xs);
            margin-bottom: var(--space-lg);
        }}

        .tab-btn {{
            min-height: 36px;
            padding: 0 2px;
            border: none;
            border-bottom: 2px solid transparent;
            border-radius: 0;
            background-color: transparent;
            color: var(--color-ink-2);
            font-family: var(--font-body);
            font-size: 15px;
            font-weight: 500;
            cursor: pointer;
            margin-right: var(--space-md);
            transition: border-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out);
        }}

        .tab-btn:hover {{
            border-bottom-color: var(--color-rule-strong);
            color: var(--color-ink);
        }}

        .tab-btn.is-active {{
            background-color: transparent;
            border-bottom-color: var(--color-accent);
            color: var(--color-ink);
            font-weight: 600;
        }}

        /* Services list (ruled rows) */
        .srv-list {{
            border-top: 2px solid var(--color-rule-strong);
        }}

        .srv-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: var(--space-lg);
            padding-block: var(--space-md);
            border-bottom: 1px solid var(--color-rule);
        }}

        .srv-row[hidden] {{
            display: none;
        }}

        .srv-row__main {{
            min-width: 0;
        }}

        .srv-row__title {{
            font-family: var(--font-body);
            font-size: 17px;
            font-weight: 500;
            line-height: 1.35;
        }}

        .srv-row__meta {{
            display: inline-block;
            margin-top: 2px;
            font-size: 13px;
            color: var(--color-muted);
        }}

        .srv-row__right {{
            display: flex;
            align-items: center;
            gap: var(--space-lg);
            flex-shrink: 0;
        }}

        .srv-row__dur {{
            font-size: 14px;
            color: var(--color-muted);
        }}

        .srv-row__price {{
            font-size: 17px;
            font-weight: 500;
            color: var(--color-ink);
            min-width: 82px;
            text-align: right;
        }}

        @media (max-width: 680px) {{
            .srv-row {{
                flex-direction: column;
                align-items: flex-start;
                gap: var(--space-sm);
            }}
            .srv-row__right {{
                width: 100%;
                justify-content: space-between;
            }}
            .srv-row__price {{
                text-align: left;
                min-width: auto;
            }}
        }}

        /* Booking Workbench */
        .booking-grid {{
            display: grid;
            grid-template-columns: minmax(0, 7fr) minmax(0, 5fr);
            gap: var(--space-xl);
            align-items: start;
        }}

        @media (max-width: 900px) {{
            .booking-grid {{
                grid-template-columns: minmax(0, 1fr);
            }}
        }}

        .panel {{
            background-color: var(--color-surface);
            border: 1px solid var(--color-rule);
            border-radius: var(--radius-lg);
            padding: var(--space-xl);
        }}

        @media (max-width: 600px) {{
            .panel {{
                padding: var(--space-lg);
            }}
        }}

        .field-group {{
            margin-bottom: var(--space-lg);
        }}

        .field-group:last-child {{
            margin-bottom: 0;
        }}

        .field-label {{
            display: block;
            margin-bottom: var(--space-xs);
            font-size: 14px;
            font-weight: 500;
            color: var(--color-ink-2);
        }}

        select, input[type="text"], input[type="tel"], input[type="date"], textarea {{
            width: 100%;
            min-height: 46px;
            padding: 0 var(--space-md);
            border: 1px solid var(--color-rule);
            border-radius: var(--radius-sm);
            background-color: var(--color-surface);
            color: var(--color-ink);
            font-family: var(--font-body);
            font-size: 16px;
            transition: border-color var(--dur-micro) var(--ease-out);
        }}

        select:hover, input:hover {{
            border-color: var(--color-muted);
        }}

        /* Date strip */
        .date-rail {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(72px, 1fr));
            gap: var(--space-xs);
            margin-bottom: var(--space-sm);
        }}

        .date-chip {{
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            min-height: 54px;
            padding: var(--space-xs);
            border: 1px solid var(--color-rule);
            border-radius: var(--radius-sm);
            background-color: var(--color-surface);
            color: var(--color-ink);
            cursor: pointer;
            transition: background-color var(--dur-micro) var(--ease-out), border-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out);
        }}

        .date-chip:hover {{
            border-color: var(--color-ink);
        }}

        .date-chip.is-selected {{
            background-color: var(--color-ink);
            border-color: var(--color-ink);
            color: var(--color-paper);
        }}

        .date-chip__dow {{
            font-size: 12px;
            opacity: 0.78;
        }}

        .date-chip__day {{
            font-size: 15px;
            font-weight: 500;
        }}

        /* Time slots */
        .slots-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(84px, 1fr));
            gap: var(--space-xs);
        }}

        .slot-btn {{
            min-height: 42px;
            border: 1px solid var(--color-rule-strong);
            border-radius: 999px;
            background-color: var(--color-paper-2);
            color: var(--color-ink);
            font-family: var(--font-mono);
            font-variant-numeric: tabular-nums;
            font-size: 14px;
            font-weight: 500;
            cursor: pointer;
            transition: background-color var(--dur-micro) var(--ease-out), border-color var(--dur-micro) var(--ease-out), color var(--dur-micro) var(--ease-out);
        }}

        .slot-btn:hover {{
            border-color: var(--color-ink);
            color: var(--color-ink);
        }}

        .slot-btn.is-selected {{
            background-color: var(--color-ink);
            border-color: var(--color-ink);
            color: var(--color-paper);
        }}

        .slot-status {{
            font-size: 14px;
            color: var(--color-muted);
            padding-block: var(--space-sm);
        }}

        /* Summary & notices */
        .summary-head {{
            font-size: 24px;
            padding-bottom: var(--space-sm);
            border-bottom: 1px solid var(--color-rule);
            margin-bottom: var(--space-md);
        }}

        .summary-row {{
            display: flex;
            justify-content: space-between;
            gap: var(--space-md);
            padding-block: var(--space-xs);
            font-size: 15px;
        }}

        .summary-row span:first-child {{
            color: var(--color-muted);
        }}

        .summary-row span:last-child {{
            font-weight: 500;
            text-align: right;
        }}

        .notice {{
            margin-top: var(--space-md);
            padding: var(--space-md);
            border-radius: var(--radius-sm);
            font-size: 14px;
            line-height: 1.5;
        }}

        .notice--deposit {{
            background-color: var(--color-accent-soft);
            border: 1px solid var(--color-rule);
        }}

        .notice--ok {{
            background-color: var(--color-ok-soft);
            color: var(--color-ok);
            border: 1px solid var(--color-rule);
        }}

        .notice--err {{
            background-color: var(--color-err-soft);
            color: var(--color-err);
            border: 1px solid var(--color-rule);
        }}

        .mono-code {{
            font-family: var(--font-mono);
            font-size: 13px;
            user-select: all;
        }}

        .receipt-input {{
            margin-top: var(--space-xs);
            font-size: 14px;
        }}

        .waitlist-box {{
            margin-top: var(--space-md);
            padding-top: var(--space-md);
            border-top: 1px solid var(--color-rule);
        }}

        .help-line {{
            min-height: 22px;
            margin-top: var(--space-sm);
            font-size: 14px;
        }}

        /* Reviews */
        .rev-grid {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: var(--space-lg);
        }}

        @media (max-width: 900px) {{
            .rev-grid {{
                grid-template-columns: minmax(0, 1fr);
            }}
        }}

        .rev-item {{
            padding-top: var(--space-md);
            border-top: 1px solid var(--color-rule-strong);
        }}

        .rev-item__top {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: var(--space-sm);
        }}

        .rev-item__author {{
            font-weight: 600;
            font-size: 16px;
        }}

        .rev-item__score {{
            font-size: 14px;
            color: var(--color-accent);
        }}

        .rev-item__service {{
            margin-top: 2px;
            font-size: 13px;
            color: var(--color-muted);
        }}

        .rev-item__text {{
            margin-top: var(--space-sm);
            font-size: 15px;
            color: var(--color-ink-2);
        }}

        /* Contacts & Footer */
        .contacts-grid {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: var(--space-xl);
            align-items: start;
        }}

        @media (max-width: 760px) {{
            .contacts-grid {{
                grid-template-columns: minmax(0, 1fr);
            }}
        }}

        .contact-list {{
            border-top: 1px solid var(--color-rule-strong);
        }}

        .contact-qr {{
            display: flex;
            align-items: center;
            gap: var(--space-lg);
            padding: var(--space-lg);
            background-color: var(--color-surface);
            border: 1px solid var(--color-rule);
            border-radius: var(--radius-md);
        }}

        @media (max-width: 480px) {{
            .contact-qr {{
                flex-direction: column;
                align-items: flex-start;
            }}
        }}

        .contact-label {{
            font-weight: 600;
            font-size: 16px;
        }}

        .contact-sub {{
            margin-block: var(--space-xs) var(--space-sm);
            font-size: 14px;
            color: var(--color-ink-2);
        }}

        .site-footer {{
            border-top: 1px solid var(--color-rule);
            padding-block: var(--space-xl);
            font-size: 14px;
            color: var(--color-muted);
        }}

        .site-footer__inner {{
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            gap: var(--space-md);
        }}

        .empty-msg {{
            font-size: 15px;
            color: var(--color-muted);
        }}

        @media (prefers-reduced-motion: reduce) {{
            html {{ scroll-behavior: auto; }}
            .btn, .link, .tab-btn, .date-chip, .slot-btn {{ transition: none; }}
        }}
    </style>
</head>
<body>
    <header class="site-nav">
        <div class="container site-nav__inner">
            <a href="#top" class="wordmark">{safe_studio}</a>
            <nav class="nav-links" aria-label="Навігація сайту">
                <a href="#services">Послуги</a>
                <a href="#reviews">Відгуки</a>
                <a href="#contacts">Контакти</a>
            </nav>
            <a href="#booking" class="btn btn--quiet">Записатися</a>
        </div>
    </header>

    <main id="top">
        <section class="hero">
            <div class="container hero__grid">
                <div>
                    <h1 class="hero__title">Приватний кабінет манікюру та догляду за нігтями</h1>
                    <p class="hero__lead">{safe_master}. {safe_spec}. Обирайте зручне віконце прямо тут без дзвінків і довгих переписок.</p>
                    <div class="hero__actions">
                        <a href="#booking" class="btn">Обрати час візиту</a>
                        {tg_hero_link}
                    </div>
                </div>
                <aside class="hero__sheet" aria-label="Інформація про прийом">
                    <div class="sheet-row">
                        <span class="sheet-label">Майстер</span>
                        <span class="sheet-val">{safe_master}</span>
                    </div>
                    <div class="sheet-row">
                        <span class="sheet-label">Адреса кабінету</span>
                        <span class="sheet-val">{safe_addr}</span>
                    </div>
                    <div class="sheet-row">
                        <span class="sheet-label">Телефон</span>
                        <span class="sheet-val num">{safe_phone}</span>
                    </div>
                    <div class="sheet-row">
                        <span class="sheet-label">Instagram</span>
                        <span class="sheet-val"><a class="link" href="https://instagram.com/{html.escape(insta_handle)}" target="_blank" rel="noopener">{safe_insta}</a></span>
                    </div>
                </aside>
            </div>
        </section>

        <section id="services" class="section">
            <div class="container">
                <div class="section-head">
                    <h2>Послуги та прайс</h2>
                    <p>Актуальна тривалість та вартість процедур. Натисніть «Обрати», щоб одразу переглянути вільні години.</p>
                </div>
                <div class="tabs" role="tablist" aria-label="Категорії послуг">
                    {cat_buttons_html}
                </div>
                <div class="srv-list" id="services-list">
                    {services_rows_html}
                </div>
            </div>
        </section>

        <section id="booking" class="section section--band">
            <div class="container">
                <div class="section-head">
                    <h2>Онлайн-запис</h2>
                    <p>Календар синхронізований з графіком майстра та Telegram-ботом у реальному часі.</p>
                </div>

                <div class="booking-grid">
                    <div class="panel">
                        <div class="field-group">
                            <label class="field-label" for="bk-service">1. Послуга</label>
                            <select id="bk-service" name="service_id"></select>
                        </div>

                        <div class="field-group">
                            <span class="field-label">2. Дата візиту</span>
                            <div class="date-rail" id="bk-date-rail"></div>
                            <label class="field-label" for="bk-date-input">Або оберіть іншу дату в календарі</label>
                            <input type="date" id="bk-date-input" name="date" min="{html.escape(today_str)}" value="{html.escape(today_str)}">
                        </div>

                        <div class="field-group">
                            <span class="field-label">3. Вільні вікна</span>
                            <div id="bk-slots-container" class="slots-grid" aria-live="polite"></div>
                            <div id="bk-waitlist-area" class="waitlist-box" hidden>
                                <p class="slot-status">На обрану дату немає вільних вікон. Залиште контакти у листі очікування, і ми повідомимо вас, якщо час звільниться.</p>
                                <button type="button" class="btn btn--quiet" id="bk-waitlist-btn">Стати в лист очікування на цю дату</button>
                            </div>
                        </div>
                    </div>

                    <div class="panel">
                        <h3 class="summary-head">Деталі запису</h3>
                        <div class="summary-row">
                            <span>Послуга</span>
                            <span id="sum-service">Не обрано</span>
                        </div>
                        <div class="summary-row">
                            <span>Дата</span>
                            <span id="sum-date" class="num">Не обрано</span>
                        </div>
                        <div class="summary-row">
                            <span>Час</span>
                            <span id="sum-time" class="num">Не обрано</span>
                        </div>
                        <div class="summary-row">
                            <span>Вартість</span>
                            <span id="sum-price" class="num">Не обрано</span>
                        </div>

                        <form id="bk-form" novalidate style="margin-top: 20px;">
                            <div class="field-group">
                                <label class="field-label" for="bk-name">Ваше імʼя</label>
                                <input type="text" id="bk-name" name="client_name" autocomplete="given-name" placeholder="Наприклад, Аліна" required>
                            </div>
                            <div class="field-group">
                                <label class="field-label" for="bk-phone">Номер телефону</label>
                                <input type="tel" id="bk-phone" name="client_phone" autocomplete="tel" placeholder="+380 99 123 45 67" required>
                            </div>
                            <div class="field-group">
                                <label class="field-label" for="bk-note">Побажання (необовʼязково)</label>
                                <input type="text" id="bk-note" name="notes" placeholder="Зняття, френч, укріплення">
                            </div>

                            <div id="bk-deposit-box" class="notice notice--deposit" hidden>
                                <p><strong>Передоплата для фіксації вікна:</strong> <span id="bk-deposit-amt" class="num"></span></p>
                                <p id="bk-deposit-card" style="margin-top: 6px;"></p>
                                <p id="bk-deposit-jar" style="margin-top: 4px;"></p>
                                <label class="field-label" for="bk-receipt" style="margin-top: 10px;">Скріншот оплати (можна додати зараз або надіслати в Telegram)</label>
                                <input type="file" id="bk-receipt" accept="image/*" class="receipt-input">
                            </div>

                            <div style="margin-top: 20px;">
                                <button type="submit" class="btn" id="bk-submit" style="width: 100%;">Підтвердити запис</button>
                            </div>
                            <div id="bk-feedback" class="help-line" aria-live="polite"></div>
                        </form>
                    </div>
                </div>
            </div>
        </section>

        <section id="reviews" class="section">
            <div class="container">
                <div class="section-head">
                    <h2>Відгуки клієнток</h2>
                    <p>Реальні враження та звіти про носіння покриття, зібрані після візитів.</p>
                </div>
                <div class="rev-grid">
                    {reviews_html}
                </div>
            </div>
        </section>

        <section id="contacts" class="section section--band">
            <div class="container contacts-grid">
                <div>
                    <div class="section-head" style="margin-bottom: 24px;">
                        <h2>Контакти та адреса</h2>
                    </div>
                    <div class="contact-list">
                        <div class="sheet-row">
                            <span class="sheet-label">Студія / кабінет</span>
                            <span class="sheet-val">{safe_studio}</span>
                        </div>
                        <div class="sheet-row">
                            <span class="sheet-label">Майстер</span>
                            <span class="sheet-val">{safe_master}</span>
                        </div>
                        <div class="sheet-row">
                            <span class="sheet-label">Адреса</span>
                            <span class="sheet-val">{safe_addr}</span>
                        </div>
                        <div class="sheet-row">
                            <span class="sheet-label">Телефон</span>
                            <span class="sheet-val num"><a class="link" href="tel:{safe_phone}">{safe_phone}</a></span>
                        </div>
                        <div class="sheet-row">
                            <span class="sheet-label">Instagram</span>
                            <span class="sheet-val"><a class="link" href="https://instagram.com/{html.escape(insta_handle)}" target="_blank" rel="noopener">{safe_insta}</a></span>
                        </div>
                    </div>
                </div>
                {tg_contact_block}
            </div>
        </section>
    </main>

    <footer class="site-footer">
        <div class="container site-footer__inner">
            <span>{safe_studio} ({safe_addr})</span>
            <span>Система онлайн-запису JuNailCRM · <a class="link" href="/admin">Кабінет майстра</a></span>
        </div>
    </footer>

    <script>
    (function() {{
        const STATE = {json_state};
        let selectedServiceId = STATE.services.length ? STATE.services[0].id : "";
        let selectedDate = STATE.today;
        let selectedTime = "";
        let receiptBase64 = "";

        const serviceSelect = document.getElementById("bk-service");
        const dateRail = document.getElementById("bk-date-rail");
        const dateInput = document.getElementById("bk-date-input");
        const slotsBox = document.getElementById("bk-slots-container");
        const waitlistArea = document.getElementById("bk-waitlist-area");
        const waitlistBtn = document.getElementById("bk-waitlist-btn");
        const sumService = document.getElementById("sum-service");
        const sumDate = document.getElementById("sum-date");
        const sumTime = document.getElementById("sum-time");
        const sumPrice = document.getElementById("sum-price");
        const depositBox = document.getElementById("bk-deposit-box");
        const depositAmt = document.getElementById("bk-deposit-amt");
        const depositCard = document.getElementById("bk-deposit-card");
        const depositJar = document.getElementById("bk-deposit-jar");
        const receiptInput = document.getElementById("bk-receipt");
        const form = document.getElementById("bk-form");
        const submitBtn = document.getElementById("bk-submit");
        const feedback = document.getElementById("bk-feedback");

        // Populate service dropdown
        STATE.services.forEach(s => {{
            const opt = document.createElement("option");
            opt.value = s.id;
            opt.textContent = s.title + " (" + Math.round(s.price) + " грн, " + s.duration_minutes + " хв)";
            serviceSelect.appendChild(opt);
        }});

        function updateSummary() {{
            const srv = STATE.services.find(s => s.id === selectedServiceId);
            sumService.textContent = srv ? srv.title : "Не обрано";
            sumDate.textContent = selectedDate || "Не обрано";
            sumTime.textContent = selectedTime || "Не обрано";
            sumPrice.textContent = srv ? (Math.round(srv.price) + " грн (" + srv.duration_minutes + " хв)") : "Не обрано";

            const showDeposit = STATE.depositMode === "ALL" || STATE.depositMode === "FIRST_TIME";
            if (showDeposit && parseFloat(STATE.depositAmount || "0") > 0) {{
                depositBox.hidden = false;
                depositAmt.textContent = STATE.depositAmount + " грн";
                depositCard.innerHTML = STATE.cardDetails ? 'Картка: <span class="mono-code">' + escapeHtml(STATE.cardDetails) + '</span>' : '';
                depositJar.innerHTML = STATE.jarLink ? 'Банка Monobank: <a class="link" href="' + escapeHtml(STATE.jarLink) + '" target="_blank" rel="noopener">відкрити посилання</a>' : '';
            }} else {{
                depositBox.hidden = true;
            }}
        }}

        function escapeHtml(str) {{
            return String(str).replace(/[&<>"']/g, function(m) {{
                return {{ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }}[m];
            }});
        }}

        // Build 7-day quick date strip
        const dowNames = ["Нд", "Пн", "Вт", "Ср", "Чт", "Пт", "Сб"];
        function buildDateRail() {{
            dateRail.innerHTML = "";
            const base = new Date(STATE.today + "T00:00:00");
            for (let i = 0; i < 7; i++) {{
                const d = new Date(base);
                d.setDate(base.getDate() + i);
                const iso = d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
                const btn = document.createElement("button");
                btn.type = "button";
                btn.className = "date-chip" + (iso === selectedDate ? " is-selected" : "");
                btn.innerHTML = '<span class="date-chip__dow">' + (i === 0 ? "Сьогодні" : dowNames[d.getDay()]) + '</span><span class="date-chip__day num">' + String(d.getDate()).padStart(2, "0") + '.' + String(d.getMonth() + 1).padStart(2, "0") + '</span>';
                btn.addEventListener("click", () => {{
                    selectedDate = iso;
                    dateInput.value = iso;
                    buildDateRail();
                    loadSlots();
                }});
                dateRail.appendChild(btn);
            }}
        }}

        async function loadSlots() {{
            selectedTime = "";
            updateSummary();
            waitlistArea.hidden = true;
            if (!selectedServiceId || !selectedDate) {{
                slotsBox.innerHTML = '<p class="slot-status">Оберіть послугу та дату.</p>';
                return;
            }}
            slotsBox.innerHTML = '<p class="slot-status">Перевірка вільних вікон...</p>';
            try {{
                const resp = await fetch("/api/public/slots?service_id=" + encodeURIComponent(selectedServiceId) + "&date=" + encodeURIComponent(selectedDate));
                const json = await resp.json();
                const slots = (json.success && json.data && json.data.available_slots) ? json.data.available_slots : [];
                slotsBox.innerHTML = "";
                if (!slots.length) {{
                    slotsBox.innerHTML = '<p class="slot-status">На цей день немає вільних вікон.</p>';
                    waitlistArea.hidden = false;
                    return;
                }}
                slots.forEach(slot => {{
                    const b = document.createElement("button");
                    b.type = "button";
                    b.className = "slot-btn" + (slot === selectedTime ? " is-selected" : "");
                    b.textContent = slot;
                    b.addEventListener("click", () => {{
                        selectedTime = slot;
                        slotsBox.querySelectorAll(".slot-btn").forEach(el => el.classList.remove("is-selected"));
                        b.classList.add("is-selected");
                        updateSummary();
                    }});
                    slotsBox.appendChild(b);
                }});
            }} catch (e) {{
                slotsBox.innerHTML = '<p class="slot-status">Не вдалося завантажити розклад. Спробуйте ще раз.</p>';
            }}
        }}

        // Category filter
        document.querySelectorAll(".tab-btn").forEach(btn => {{
            btn.addEventListener("click", () => {{
                document.querySelectorAll(".tab-btn").forEach(x => x.classList.remove("is-active"));
                btn.classList.add("is-active");
                const cat = btn.dataset.cat;
                document.querySelectorAll(".srv-row").forEach(row => {{
                    row.hidden = !(cat === "ALL" || row.dataset.category === cat);
                }});
            }});
        }});

        // Pick service from list
        document.querySelectorAll(".srv-pick").forEach(btn => {{
            btn.addEventListener("click", () => {{
                selectedServiceId = btn.dataset.serviceId;
                serviceSelect.value = selectedServiceId;
                loadSlots();
                document.getElementById("booking").scrollIntoView({{ behavior: "smooth" }});
            }});
        }});

        serviceSelect.addEventListener("change", () => {{
            selectedServiceId = serviceSelect.value;
            loadSlots();
        }});

        dateInput.addEventListener("change", () => {{
            selectedDate = dateInput.value || STATE.today;
            buildDateRail();
            loadSlots();
        }});

        // Compress uploaded receipt photo on client side
        if (receiptInput) {{
            receiptInput.addEventListener("change", () => {{
                const file = receiptInput.files && receiptInput.files[0];
                if (!file) {{ receiptBase64 = ""; return; }}
                const reader = new FileReader();
                reader.onload = function(ev) {{
                    const img = new Image();
                    img.onload = function() {{
                        const canvas = document.createElement("canvas");
                        const maxDim = 900;
                        let w = img.width, h = img.height;
                        if (w > maxDim || h > maxDim) {{
                            const ratio = Math.min(maxDim / w, maxDim / h);
                            w = Math.round(w * ratio);
                            h = Math.round(h * ratio);
                        }}
                        canvas.width = w;
                        canvas.height = h;
                        canvas.getContext("2d").drawImage(img, 0, 0, w, h);
                        receiptBase64 = canvas.toDataURL("image/jpeg", 0.75);
                    }};
                    img.src = ev.target.result;
                }};
                reader.readAsDataURL(file);
            }});
        }}

        // Waitlist submit
        waitlistBtn.addEventListener("click", async () => {{
            const name = document.getElementById("bk-name").value.trim();
            const phone = document.getElementById("bk-phone").value.trim();
            if (!name || phone.length < 7) {{
                feedback.innerHTML = '<div class="notice notice--err">Для листа очікування вкажіть ваше імʼя та номер телефону праворуч.</div>';
                document.getElementById(name ? "bk-phone" : "bk-name").focus();
                return;
            }}
            waitlistBtn.disabled = true;
            try {{
                const res = await fetch("/api/public/waitlist", {{
                    method: "POST",
                    headers: {{ "Content-Type": "application/json" }},
                    body: JSON.stringify({{
                        service_id: selectedServiceId,
                        preferred_date: selectedDate,
                        client_name: name,
                        client_phone: phone
                    }})
                }});
                const data = await res.json();
                if (data.success) {{
                    feedback.innerHTML = '<div class="notice notice--ok">Додано до листа очікування на ' + escapeHtml(selectedDate) + '. Щойно звільниться час, майстер звʼяжеться з вами.</div>';
                }} else {{
                    feedback.innerHTML = '<div class="notice notice--err">' + escapeHtml((data.error && data.error.message) || "Не вдалося додати заявку.") + '</div>';
                }}
            }} catch (err) {{
                feedback.innerHTML = '<div class="notice notice--err">Помилка зʼєднання. Спробуйте ще раз.</div>';
            }} finally {{
                waitlistBtn.disabled = false;
            }}
        }});

        // Submit booking
        form.addEventListener("submit", async (e) => {{
            e.preventDefault();
            feedback.innerHTML = "";
            if (!selectedServiceId) {{
                feedback.innerHTML = '<div class="notice notice--err">Оберіть послугу.</div>';
                return;
            }}
            if (!selectedTime) {{
                feedback.innerHTML = '<div class="notice notice--err">Оберіть вільну годину в розкладі ліворуч.</div>';
                return;
            }}
            const clientName = document.getElementById("bk-name").value.trim();
            const clientPhone = document.getElementById("bk-phone").value.trim();
            const notes = document.getElementById("bk-note").value.trim();
            if (!clientName) {{
                feedback.innerHTML = '<div class="notice notice--err">Введіть ваше імʼя.</div>';
                document.getElementById("bk-name").focus();
                return;
            }}
            if (clientPhone.replace(/[^0-9]/g, "").length < 9) {{
                feedback.innerHTML = '<div class="notice notice--err">Введіть коректний номер телефону.</div>';
                document.getElementById("bk-phone").focus();
                return;
            }}

            submitBtn.disabled = true;
            submitBtn.textContent = "Збереження запису...";
            try {{
                const res = await fetch("/api/public/book", {{
                    method: "POST",
                    headers: {{ "Content-Type": "application/json" }},
                    body: JSON.stringify({{
                        service_id: selectedServiceId,
                        date: selectedDate,
                        start_time: selectedTime,
                        client_name: clientName,
                        client_phone: clientPhone,
                        notes: notes,
                        receipt_base64: receiptBase64
                    }})
                }});
                const json = await res.json();
                if (json.success && json.data) {{
                    const d = json.data;
                    let tgHint = STATE.botUrl ? ' Якщо бажаєте отримувати нагадування у Telegram, перейдіть у <a class="link" href="' + escapeHtml(STATE.botUrl) + '" target="_blank" rel="noopener">бот майстра</a>.' : '';
                    let depHint = d.deposit_required ? '<br>Передоплата: <strong>' + Math.round(d.deposit_amount) + ' грн</strong>.' : '';
                    feedback.innerHTML = '<div class="notice notice--ok">Запис прийнято на <strong>' + escapeHtml(d.date) + ' о ' + escapeHtml(d.start_time) + '</strong> (' + escapeHtml(d.service_title) + '). Майстер отримав сповіщення та підтвердить візит найближчим часом.' + depHint + tgHint + '</div>';
                    form.reset();
                    receiptBase64 = "";
                    loadSlots();
                }} else {{
                    const msg = (json.error && json.error.message) || "Цей час уже зайнятий. Оберіть інше віконце.";
                    feedback.innerHTML = '<div class="notice notice--err">' + escapeHtml(msg) + '</div>';
                    if (res.status === 409) {{
                        loadSlots();
                    }}
                }}
            }} catch (err) {{
                feedback.innerHTML = '<div class="notice notice--err">Мережева помилка при створенні запису. Перевірте інтернет.</div>';
            }} finally {{
                submitBtn.disabled = false;
                submitBtn.textContent = "Підтвердити запис";
            }}
        }});

        buildDateRail();
        updateSummary();
        loadSlots();
    }})();
    </script>
</body>
</html>"""
