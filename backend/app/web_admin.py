import html
import json
from typing import Any


def render_admin_panel_html(
    studio_name: str,
    bot_username: str,
    categories_data: list[dict[str, Any]],
    today_str: str,
) -> str:
    safe_studio = html.escape(studio_name or "JuNail Studio")
    clean_bot = (bot_username or "").lstrip("@").strip()
    bot_url = f"https://t.me/{clean_bot}" if clean_bot else ""
    state_json = json.dumps(
        {
            "studioName": studio_name or "JuNail Studio",
            "botUrl": bot_url,
            "categories": categories_data,
            "today": today_str,
        },
        ensure_ascii=False,
    )

    bot_login_hint = (
        f'<a class="link" href="{html.escape(bot_url)}" target="_blank" rel="noopener">Відкрити @{html.escape(clean_bot)}</a>'
        if bot_url
        else "Telegram-бот студії"
    )

    return f"""<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="Веб-кабінет приватного майстра манікюру JuNail: записи, розклад, прайс, клієнти, фінанси та налаштування.">
    <title>{safe_studio}: Кабінет майстра</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=JetBrains+Mono:wght@400;500&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        /* Hallmark · warm-linen admin workbench */
        :root {{
            --color-paper: oklch(96.5% 0.011 75);
            --color-paper-2: oklch(93.8% 0.015 72);
            --color-surface: oklch(99.2% 0.004 75);
            --color-ink: oklch(18% 0.016 52);
            --color-ink-2: oklch(40% 0.016 52);
            --color-muted: oklch(54% 0.014 55);
            --color-rule: oklch(88% 0.015 70);
            --color-rule-strong: oklch(76% 0.018 66);
            --color-accent: oklch(47% 0.135 6);
            --color-accent-hover: oklch(40% 0.145 6);
            --color-accent-soft: oklch(94% 0.025 8);
            --color-accent-ink: oklch(98.5% 0.004 75);
            --color-ok: oklch(46% 0.115 152);
            --color-ok-bg: oklch(95% 0.025 152);
            --color-warn: oklch(42% 0.13 72);
            --color-warn-bg: oklch(96% 0.03 75);
            --color-err: oklch(49% 0.155 24);
            --color-err-bg: oklch(95% 0.03 24);
            --color-scrim: oklch(18% 0.016 52 / 0.55);

            --font-display: 'Cormorant Garamond', Georgia, serif;
            --font-body: 'Manrope', -apple-system, BlinkMacSystemFont, sans-serif;
            --font-mono: 'JetBrains Mono', monospace;

            --radius-sm: 6px;
            --radius-md: 10px;
            --radius-lg: 14px;
            --ease-out: cubic-bezier(0.22, 1, 0.36, 1);
        }}

        *, *::before, *::after {{ box-sizing: border-box; }}

        html {{
            overflow-x: clip;
            scrollbar-color: var(--color-rule-strong) var(--color-paper);
        }}

        body {{
            margin: 0;
            min-height: 100dvh;
            overflow-x: clip;
            background-color: var(--color-paper);
            color: var(--color-ink);
            caret-color: var(--color-accent);
            font-family: var(--font-body);
            font-size: 15px;
            line-height: 1.5;
            -webkit-font-smoothing: antialiased;
        }}

        ::selection {{
            background-color: var(--color-accent-soft);
            color: var(--color-ink);
        }}

        :focus-visible {{
            outline: 2px solid var(--color-accent);
            outline-offset: 2px;
        }}

        h1, h2, h3 {{
            margin: 0;
            font-family: var(--font-display);
            font-weight: 600;
            color: var(--color-ink);
            text-wrap: balance;
        }}

        .num {{
            font-family: var(--font-mono);
            font-variant-numeric: tabular-nums;
        }}

        .container {{
            max-width: 1180px;
            margin-inline: auto;
            padding-inline: clamp(16px, 3vw, 32px);
        }}

        /* Top bar */
        .topbar {{
            position: sticky;
            top: 0;
            z-index: 50;
            background: var(--color-paper);
            border-bottom: 1px solid var(--color-rule);
        }}

        .topbar__inner {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
            min-height: 64px;
            flex-wrap: wrap;
            padding-block: 8px;
        }}

        .wordmark {{
            font-family: var(--font-display);
            font-size: 24px;
            font-weight: 600;
            text-decoration: none;
            color: var(--color-ink);
        }}

        .topbar__meta {{
            display: flex;
            align-items: center;
            gap: 12px;
            flex-wrap: wrap;
        }}

        .master-pill {{
            font-size: 13px;
            color: var(--color-ink-2);
            padding: 4px 12px;
            border: 1px solid var(--color-rule);
            border-radius: 999px;
            background: var(--color-surface);
        }}

        /* Buttons */
        .btn {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            min-height: 44px;
            padding: 0 20px;
            border: 1px solid var(--color-accent);
            border-radius: var(--radius-sm);
            background: var(--color-accent);
            color: var(--color-accent-ink);
            font-family: var(--font-body);
            font-size: 14px;
            font-weight: 600;
            text-decoration: none;
            cursor: pointer;
            white-space: nowrap;
            transition: background-color 140ms var(--ease-out), border-color 140ms var(--ease-out), transform 100ms var(--ease-out);
        }}
        .btn:hover {{ background: var(--color-accent-hover); border-color: var(--color-accent-hover); }}
        .btn:active, .btn--quiet:active, .pill-btn:active {{ transform: translateY(1px); }}
        .btn:disabled {{ opacity: 0.55; cursor: not-allowed; }}

        .btn--quiet {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            min-height: 36px;
            padding: 0 12px;
            border: 1px solid var(--color-rule-strong);
            border-radius: var(--radius-sm);
            background: transparent;
            color: var(--color-ink);
            font-family: var(--font-body);
            font-size: 13px;
            font-weight: 500;
            text-decoration: none;
            cursor: pointer;
            white-space: nowrap;
        }}
        .btn--quiet:hover {{ background: var(--color-paper-2); border-color: var(--color-ink); }}

        .btn--ok {{
            border-color: var(--color-ok);
            color: var(--color-ok);
        }}
        .btn--ok:hover {{ background: var(--color-ok-bg); }}

        .btn--danger {{
            border-color: var(--color-err);
            color: var(--color-err);
        }}
        .btn--danger:hover {{ background: var(--color-err-bg); }}

        .link {{
            color: var(--color-accent);
            text-decoration: underline;
            text-underline-offset: 3px;
        }}

        /* Login View */
        .login-wrap {{
            min-height: calc(100dvh - 64px);
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 24px 16px;
        }}
        .login-wrap[hidden],
        .master-pill[hidden],
        .btn--quiet[hidden] {{ display: none; }}

        .login-card {{
            width: 100%;
            max-width: 440px;
            background: var(--color-surface);
            border: 1px solid var(--color-rule);
            border-radius: var(--radius-lg);
            padding: 32px 28px;
        }}

        .login-card h1 {{
            font-size: 32px;
            line-height: 1.1;
            margin-bottom: 12px;
        }}

        .login-card__desc {{
            color: var(--color-ink-2);
            font-size: 14px;
            margin-bottom: 20px;
        }}

        .otp-input {{
            width: 100%;
            height: 54px;
            border: 1px solid var(--color-rule-strong);
            border-radius: var(--radius-md);
            background: var(--color-paper);
            color: var(--color-ink);
            font-family: var(--font-mono);
            font-size: 26px;
            font-weight: 600;
            letter-spacing: 0.35em;
            text-align: center;
            margin-bottom: 16px;
        }}

        /* Admin Workspace */
        .admin-shell {{
            padding-block: 24px 56px;
        }}

        .tabs-bar {{
            display: flex;
            gap: 20px;
            border-bottom: 1px solid var(--color-rule);
            margin-bottom: 24px;
            overflow-x: auto;
        }}

        .tab-btn {{
            min-height: 40px;
            padding: 0 2px;
            border: none;
            border-bottom: 2px solid transparent;
            background: transparent;
            color: var(--color-ink-2);
            font-family: var(--font-body);
            font-size: 15px;
            font-weight: 500;
            cursor: pointer;
            white-space: nowrap;
        }}

        .tab-btn.is-active {{
            color: var(--color-ink);
            font-weight: 600;
            border-bottom-color: var(--color-accent);
        }}

        .section-head {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            flex-wrap: wrap;
            margin-bottom: 16px;
        }}

        .section-head h2 {{
            font-size: 28px;
        }}

        .filter-row {{
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
            margin-bottom: 16px;
        }}

        .pill-btn {{
            min-height: 36px;
            padding: 0 12px;
            border: 1px solid var(--color-rule-strong);
            border-radius: 999px;
            background: transparent;
            color: var(--color-ink-2);
            font-family: var(--font-body);
            font-size: 13px;
            cursor: pointer;
        }}

        .pill-btn.is-active {{
            background: var(--color-paper-2);
            border-color: var(--color-ink);
            color: var(--color-ink);
            font-weight: 600;
        }}

        .panel {{
            background: var(--color-surface);
            border: 1px solid var(--color-rule);
            border-radius: var(--radius-lg);
            padding: 20px;
            margin-bottom: 20px;
        }}

        .grid-2 {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 16px;
        }}

        .grid-4 {{
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 16px;
            margin-bottom: 20px;
        }}

        @media (max-width: 860px) {{
            .grid-4 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
            .grid-2 {{ grid-template-columns: 1fr; }}
        }}

        .kpi-card {{
            background: var(--color-surface);
            border: 1px solid var(--color-rule);
            border-radius: var(--radius-md);
            padding: 16px;
        }}

        .kpi-label {{
            font-size: 12px;
            color: var(--color-muted);
            margin-bottom: 4px;
        }}

        .kpi-val {{
            font-size: 24px;
            font-weight: 600;
        }}

        /* List cards */
        .apt-list {{
            display: flex;
            flex-direction: column;
            gap: 12px;
        }}

        .apt-card {{
            background: var(--color-surface);
            border: 1px solid var(--color-rule);
            border-radius: var(--radius-md);
            padding: 16px;
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 16px;
            flex-wrap: wrap;
        }}

        .apt-title {{
            font-weight: 600;
            font-size: 16px;
            margin-bottom: 4px;
        }}

        .apt-sub {{
            font-size: 13.5px;
            color: var(--color-ink-2);
        }}

        .apt-actions {{
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
            align-items: center;
        }}

        .badge {{
            display: inline-block;
            padding: 4px 8px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 600;
        }}
        .badge--pending {{ background: var(--color-warn-bg); color: var(--color-warn); }}
        .badge--confirmed {{ background: var(--color-accent-soft); color: var(--color-accent); }}
        .badge--completed {{ background: var(--color-ok-bg); color: var(--color-ok); }}
        .badge--cancelled {{ background: var(--color-err-bg); color: var(--color-err); }}

        /* Forms & Tables */
        .field-group {{
            margin-bottom: 12px;
        }}

        .field-label {{
            display: block;
            font-size: 13px;
            font-weight: 600;
            color: var(--color-ink-2);
            margin-bottom: 4px;
        }}

        .input, .select {{
            width: 100%;
            min-height: 40px;
            padding: 8px 12px;
            border: 1px solid var(--color-rule-strong);
            border-radius: var(--radius-sm);
            background: var(--color-paper);
            color: var(--color-ink);
            font-family: var(--font-body);
            font-size: 14px;
        }}

        .data-table {{
            width: 100%;
            border-collapse: collapse;
        }}

        .data-table th, .data-table td {{
            text-align: left;
            padding: 12px 12px;
            border-bottom: 1px solid var(--color-rule);
            font-size: 14px;
            vertical-align: middle;
        }}

        .data-table th {{
            font-size: 13px;
            color: var(--color-muted);
            font-weight: 600;
        }}

        .table-wrap {{
            overflow-x: auto;
        }}

        .notice {{
            padding: 12px 16px;
            border-radius: var(--radius-sm);
            font-size: 13.5px;
            margin-bottom: 16px;
        }}
        .notice--ok {{ background: var(--color-ok-bg); color: var(--color-ok); border: 1px solid var(--color-ok); }}
        .notice--err {{ background: var(--color-err-bg); color: var(--color-err); border: 1px solid var(--color-err); }}

        /* Modal */
        .modal-backdrop {{
            position: fixed;
            inset: 0;
            background: var(--color-scrim);
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 16px;
            z-index: 200;
        }}
        .modal-backdrop[hidden] {{ display: none; }}

        .modal-card {{
            width: 100%;
            max-width: 480px;
            max-height: 90dvh;
            overflow-y: auto;
            background: var(--color-surface);
            border: 1px solid var(--color-rule);
            border-radius: var(--radius-lg);
            padding: 24px;
        }}

        .toast {{
            position: fixed;
            bottom: 20px;
            right: 20px;
            z-index: 300;
            background: var(--color-ink);
            color: var(--color-paper);
            padding: 12px 16px;
            border-radius: var(--radius-md);
            font-size: 13.5px;
            max-width: 340px;
        }}
        .toast[hidden] {{ display: none; }}

        @media (prefers-reduced-motion: reduce) {{
            .btn, .btn--quiet, .pill-btn {{ transition: none; }}
        }}
    </style>
</head>
<body>
    <header class="topbar">
        <div class="container topbar__inner">
            <a href="/" class="wordmark">{safe_studio}</a>
            <div class="topbar__meta">
                <span id="hdr-master" class="master-pill" hidden></span>
                <a href="/" class="btn--quiet">На сайт запису</a>
                <button type="button" id="hdr-refresh" class="btn--quiet" hidden>Оновити</button>
                <button type="button" id="hdr-logout" class="btn--quiet" hidden>Вийти</button>
            </div>
        </div>
    </header>

    <section id="login-view" class="login-wrap">
        <div class="login-card">
            <h1>Кабінет майстра: вхід</h1>
            <p class="login-card__desc">
                Надішліть боту команду <code>/login</code> або <code>/webadmin</code> ({bot_login_hint}).
                Бот згенерує одноразовий 6-значний пароль, дійсний 15 хвилин.
            </p>
            <div id="login-notice"></div>
            <form id="login-form">
                <label class="field-label" for="otp-code">Динамічний 6-значний пароль</label>
                <input id="otp-code" class="otp-input" type="text" inputmode="numeric" maxlength="6" placeholder="000000" autocomplete="one-time-code" required>
                <button type="submit" id="login-btn" class="btn" style="width: 100%;">Увійти в кабінет</button>
            </form>
        </div>
    </section>

    <main id="app-view" class="container admin-shell" hidden>
        <div class="tabs-bar" role="tablist">
            <button type="button" class="tab-btn is-active" data-tab="appointments">Записи</button>
            <button type="button" class="tab-btn" data-tab="services">Послуги та прайс</button>
            <button type="button" class="tab-btn" data-tab="schedule">Графік роботи</button>
            <button type="button" class="tab-btn" data-tab="clients">Клієнти та відгуки</button>
            <button type="button" class="tab-btn" data-tab="settings">Фінанси й кабінет</button>
        </div>

        <!-- TAB 1: APPOINTMENTS & WAITLIST -->
        <section id="tab-appointments" class="tab-pane">
            <div class="section-head">
                <h2>Записи та віконця</h2>
                <button type="button" class="btn" id="btn-open-create-apt">+ Новий запис</button>
            </div>
            <div class="filter-row" id="apt-filters">
                <button type="button" class="pill-btn is-active" data-filter="upcoming">Найближчі</button>
                <button type="button" class="pill-btn" data-filter="today">Сьогодні</button>
                <button type="button" class="pill-btn" data-filter="pending">Очікують</button>
                <button type="button" class="pill-btn" data-filter="all">Усі</button>
            </div>
            <div id="apt-list" class="apt-list"></div>

            <div class="panel" style="margin-top: 24px;">
                <div class="section-head" style="margin-bottom: 10px;">
                    <h3 style="font-size: 22px;">Лист очікування клієнтів</h3>
                </div>
                <div id="waitlist-box"></div>
            </div>
        </section>

        <!-- TAB 2: SERVICES -->
        <section id="tab-services" class="tab-pane" hidden>
            <div class="section-head">
                <h2>Послуги та прайс</h2>
            </div>
            <div class="panel">
                <h3 style="font-size: 20px; margin-bottom: 12px;">Додати нову послугу</h3>
                <form id="add-srv-form" class="grid-2">
                    <div class="field-group">
                        <label class="field-label" for="srv-cat">Категорія</label>
                        <select id="srv-cat" class="select"></select>
                    </div>
                    <div class="field-group">
                        <label class="field-label" for="srv-title">Назва процедури</label>
                        <input id="srv-title" class="input" type="text" placeholder="Наприклад: Манікюр із покриттям" required>
                    </div>
                    <div class="field-group">
                        <label class="field-label" for="srv-price">Ціна (грн)</label>
                        <input id="srv-price" class="input num" type="number" min="0" step="10" value="650" required>
                    </div>
                    <div class="field-group">
                        <label class="field-label" for="srv-dur">Тривалість (хв) / Перерва (хв)</label>
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px;">
                            <input id="srv-dur" class="input num" type="number" min="15" step="5" value="90" required>
                            <input id="srv-buf" class="input num" type="number" min="0" step="5" value="15" required>
                        </div>
                    </div>
                    <div style="grid-column: 1 / -1;">
                        <button type="submit" class="btn">Додати послугу в прайс</button>
                    </div>
                </form>
            </div>
            <div class="panel table-wrap">
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Послуга</th>
                            <th>Ціна</th>
                            <th>Час + перерва</th>
                            <th>Статус</th>
                            <th>Дії</th>
                        </tr>
                    </thead>
                    <tbody id="srv-tbody"></tbody>
                </table>
            </div>
        </section>

        <!-- TAB 3: SCHEDULE -->
        <section id="tab-schedule" class="tab-pane" hidden>
            <div class="section-head">
                <h2>Графік роботи та вихідні</h2>
            </div>
            <div class="panel table-wrap">
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>День тижня</th>
                            <th>Робочий день</th>
                            <th>Початок</th>
                            <th>Кінець</th>
                            <th>Крок (хв)</th>
                        </tr>
                    </thead>
                    <tbody id="sched-tbody"></tbody>
                </table>
                <div style="margin-top: 14px;">
                    <button type="button" class="btn" id="btn-save-schedule">Зберегти тижневий графік</button>
                </div>
            </div>

            <div class="panel">
                <h3 style="font-size: 20px; margin-bottom: 12px;">Винятки та вихідні дні на конкретну дату</h3>
                <form id="exc-form" class="grid-2" style="margin-bottom: 16px;">
                    <div class="field-group">
                        <label class="field-label" for="exc-date">Дата</label>
                        <input id="exc-date" class="input num" type="date" required>
                    </div>
                    <div class="field-group">
                        <label class="field-label" for="exc-reason">Примітка (напр. Вихідний / Відпустка)</label>
                        <input id="exc-reason" class="input" type="text" value="Вихідний">
                    </div>
                    <div class="field-group">
                        <label class="field-label" for="exc-off">Тип дня</label>
                        <select id="exc-off" class="select">
                            <option value="true">Повний вихідний (без записів)</option>
                            <option value="false">Спеціальні години роботи</option>
                        </select>
                    </div>
                    <div class="field-group" id="exc-hours-box" hidden>
                        <label class="field-label">Спеціальні години (з / до)</label>
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px;">
                            <input id="exc-start" class="input num" type="time" value="10:00">
                            <input id="exc-end" class="input num" type="time" value="16:00">
                        </div>
                    </div>
                    <div style="grid-column: 1 / -1;">
                        <button type="submit" class="btn">Додати виняток у графік</button>
                    </div>
                </form>
                <div id="exc-list"></div>
            </div>
        </section>

        <!-- TAB 4: CLIENTS & REVIEWS -->
        <section id="tab-clients" class="tab-pane" hidden>
            <div class="section-head">
                <h2>Клієнти та відгуки</h2>
            </div>
            <div class="panel">
                <div class="field-group" style="max-width: 360px;">
                    <label class="field-label" for="client-search">Пошук клієнта</label>
                    <input id="client-search" class="input" type="text" placeholder="Імʼя або номер телефону">
                </div>
                <div class="table-wrap">
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th>Імʼя</th>
                                <th>Телефон</th>
                                <th>Візити / Борг / Знижка</th>
                                <th>Нотатки</th>
                                <th>Знижка</th>
                            </tr>
                        </thead>
                        <tbody id="clients-tbody"></tbody>
                    </table>
                </div>
            </div>

            <div class="panel">
                <h3 style="font-size: 22px; margin-bottom: 12px;">Відгуки клієнтів (модерація для сайту)</h3>
                <div id="reviews-list" class="apt-list"></div>
            </div>
        </section>

        <!-- TAB 5: FINANCE & STUDIO SETTINGS -->
        <section id="tab-settings" class="tab-pane" hidden>
            <div class="section-head">
                <h2>Фінанси за поточний місяць</h2>
            </div>
            <div class="grid-4" id="fin-kpis"></div>

            <div class="section-head">
                <h2>Профіль майстра</h2>
            </div>
            <form id="master-form" class="panel grid-2">
                <div class="field-group">
                    <label class="field-label" for="m-name">Імʼя майстра (показується на сайті)</label>
                    <input id="m-name" class="input" type="text" required>
                </div>
                <div class="field-group">
                    <label class="field-label" for="m-spec">Спеціалізація</label>
                    <input id="m-spec" class="input" type="text" placeholder="Приватний майстер манікюру та педикюру">
                </div>
                <div class="field-group">
                    <label class="field-label" for="m-phone">Телефон майстра</label>
                    <input id="m-phone" class="input" type="text">
                </div>
                <div class="field-group">
                    <label class="field-label" for="m-tg">Telegram ID (числовий, для сповіщень)</label>
                    <input id="m-tg" class="input num" type="text" placeholder="Отримується командою /myid у боті">
                </div>
                <div style="grid-column: 1 / -1;">
                    <button type="submit" class="btn">Зберегти профіль майстра</button>
                </div>
            </form>

            <div class="section-head">
                <h2>Налаштування кабінету, оплати та Telegram</h2>
            </div>
            <form id="settings-form" class="panel grid-2">
                <div class="field-group">
                    <label class="field-label" for="st-name">Назва кабінету / бренду</label>
                    <input id="st-name" class="input" type="text">
                </div>
                <div class="field-group">
                    <label class="field-label" for="st-phone">Контактний телефон</label>
                    <input id="st-phone" class="input" type="text">
                </div>
                <div class="field-group">
                    <label class="field-label" for="st-addr">Адреса прийому</label>
                    <input id="st-addr" class="input" type="text">
                </div>
                <div class="field-group">
                    <label class="field-label" for="st-insta">Instagram</label>
                    <input id="st-insta" class="input" type="text">
                </div>
                <div class="field-group">
                    <label class="field-label" for="st-dep-mode">Режим завдатку</label>
                    <select id="st-dep-mode" class="select">
                        <option value="NONE">Без передоплати</option>
                        <option value="FIRST_TIME">Лише новим клієнтам</option>
                        <option value="ALL">Усім клієнтам</option>
                    </select>
                </div>
                <div class="field-group">
                    <label class="field-label" for="st-dep-amt">Сума завдатку (грн)</label>
                    <input id="st-dep-amt" class="input num" type="number" min="0" step="50">
                </div>
                <div class="field-group">
                    <label class="field-label" for="st-card">Реквізити картки</label>
                    <input id="st-card" class="input" type="text">
                </div>
                <div class="field-group">
                    <label class="field-label" for="st-jar">Посилання на Monobank Банку</label>
                    <input id="st-jar" class="input" type="text">
                </div>
                <div class="field-group">
                    <label class="field-label" for="st-tg-notify">Сповіщення майстру в Telegram про нові записи</label>
                    <select id="st-tg-notify" class="select">
                        <option value="true">Увімкнено</option>
                        <option value="false">Вимкнено</option>
                    </select>
                </div>
                <div style="grid-column: 1 / -1;">
                    <button type="submit" class="btn">Зберегти налаштування кабінету</button>
                </div>
            </form>
        </section>
    </main>

    <!-- Create Appointment Modal -->
    <div id="apt-modal" class="modal-backdrop" hidden>
        <div class="modal-card">
            <div class="section-head" style="margin-bottom: 12px;">
                <h3 style="font-size: 24px;">Новий запис вручну</h3>
                <button type="button" class="btn--quiet" id="btn-close-apt-modal">Закрити</button>
            </div>
            <form id="create-apt-form">
                <div class="field-group">
                    <label class="field-label" for="new-apt-srv">Послуга</label>
                    <select id="new-apt-srv" class="select" required></select>
                </div>
                <div class="grid-2">
                    <div class="field-group">
                        <label class="field-label" for="new-apt-date">Дата</label>
                        <input id="new-apt-date" class="input num" type="date" required>
                    </div>
                    <div class="field-group">
                        <label class="field-label" for="new-apt-time">Час початку</label>
                        <input id="new-apt-time" class="input num" type="time" value="10:00" required>
                    </div>
                </div>
                <div class="field-group">
                    <label class="field-label" for="new-apt-name">Імʼя клієнта</label>
                    <input id="new-apt-name" class="input" type="text" placeholder="Ірина" required>
                </div>
                <div class="field-group">
                    <label class="field-label" for="new-apt-phone">Телефон клієнта</label>
                    <input id="new-apt-phone" class="input" type="tel" placeholder="+380991234567" required>
                </div>
                <button type="submit" class="btn" style="width: 100%;">Створити запис</button>
            </form>
        </div>
    </div>

    <!-- Receipt Preview Modal -->
    <div id="receipt-modal" class="modal-backdrop" hidden>
        <div class="modal-card">
            <div class="section-head" style="margin-bottom: 12px;">
                <h3 style="font-size: 22px;">Чек передоплати</h3>
                <button type="button" class="btn--quiet" id="btn-close-receipt">Закрити</button>
            </div>
            <div id="receipt-img-wrap"></div>
        </div>
    </div>

    <div id="toast" class="toast" hidden></div>

    <script>
    (function() {{
        const INIT = {state_json};
        const TOKEN_KEY = "junail_admin_token";
        const DAYS_UA = ["Понеділок", "Вівторок", "Середа", "Четвер", "Пʼятниця", "Субота", "Неділя"];

        let token = localStorage.getItem(TOKEN_KEY) || "";
        let store = {{
            appointments: [],
            clients: [],
            services: [],
            reviews: [],
            schedules: [],
            exceptions: [],
            waitlist: [],
            settings: {{}},
            finance: null
        }};
        let aptFilter = "upcoming";
        let masterId = "m-01";

        const loginView = document.getElementById("login-view");
        const appView = document.getElementById("app-view");
        const loginNotice = document.getElementById("login-notice");
        const otpInput = document.getElementById("otp-code");
        const hdrMaster = document.getElementById("hdr-master");
        const hdrRefresh = document.getElementById("hdr-refresh");
        const hdrLogout = document.getElementById("hdr-logout");
        const toastEl = document.getElementById("toast");

        function escapeHtml(str) {{
            return String(str || "")
                .replace(/&/g, "&amp;")
                .replace(/</g, "&lt;")
                .replace(/>/g, "&gt;")
                .replace(/"/g, "&quot;")
                .replace(/'/g, "&#39;");
        }}

        function showToast(msg) {{
            toastEl.textContent = msg;
            toastEl.hidden = false;
            clearTimeout(window.__toastTimer);
            window.__toastTimer = setTimeout(() => {{ toastEl.hidden = true; }}, 3200);
        }}

        async function apiExec(action, payload) {{
            const headers = {{ "Content-Type": "application/json" }};
            if (token) headers["Authorization"] = "Bearer " + token;
            const res = await fetch("/exec?action=" + encodeURIComponent(action), {{
                method: "POST",
                headers,
                body: JSON.stringify(payload || {{}})
            }});
            if (res.status === 401 || res.status === 403) {{
                handleSessionExpired("Сесія завершилась. Отримайте новий 6-значний код командою /login або /webadmin у Telegram-боті.");
                throw new Error("UNAUTHORIZED");
            }}
            const json = await res.json();
            if (!json.success && json.error && json.error.code === "UNAUTHORIZED") {{
                handleSessionExpired("Сесія завершилась. Отримайте новий 6-значний код командою /login або /webadmin у Telegram-боті.");
                throw new Error("UNAUTHORIZED");
            }}
            if (!res.ok || !json.success) {{
                throw new Error((json.error && json.error.message) || ("Помилка (" + res.status + ")"));
            }}
            return json.data;
        }}

        function padTime(t) {{
            const s = String(t || "").trim();
            if (/^\\d:\\d{{2}}$/.test(s)) return "0" + s;
            if (/^\\d{{2}}:\\d{{2}}$/.test(s)) return s;
            return "09:00";
        }}

        function handleSessionExpired(msg) {{
            token = "";
            localStorage.removeItem(TOKEN_KEY);
            loginView.hidden = false;
            appView.hidden = true;
            hdrMaster.hidden = true;
            hdrRefresh.hidden = true;
            hdrLogout.hidden = true;
            if (msg) {{
                loginNotice.innerHTML = '<div class="notice notice--err">' + escapeHtml(msg) + '</div>';
            }}
        }}

        function showDashboard() {{
            loginView.hidden = true;
            appView.hidden = false;
            hdrMaster.hidden = false;
            hdrRefresh.hidden = false;
            hdrLogout.hidden = false;
            window.scrollTo(0, 0);
        }}

        // Populate static category select
        const catSelect = document.getElementById("srv-cat");
        (INIT.categories || []).forEach(c => {{
            const opt = document.createElement("option");
            opt.value = c.id;
            opt.textContent = c.name;
            catSelect.appendChild(opt);
        }});
        document.getElementById("new-apt-date").value = INIT.today;
        document.getElementById("exc-date").value = INIT.today;

        // Login form
        document.getElementById("login-form").addEventListener("submit", async (e) => {{
            e.preventDefault();
            loginNotice.innerHTML = "";
            const code = otpInput.value.replace(/[^0-9]/g, "").slice(0, 6);
            if (code.length !== 6) {{
                loginNotice.innerHTML = '<div class="notice notice--err">Введіть рівно 6 цифр динамічного пароля.</div>';
                return;
            }}
            const btn = document.getElementById("login-btn");
            btn.disabled = true;
            btn.textContent = "Перевірка коду...";
            try {{
                const data = await apiExec("auth_exchange_code", {{
                    otp_code: code,
                    device_name: "Web Admin Browser"
                }});
                token = data.device_token;
                masterId = data.master_id || "m-01";
                localStorage.setItem(TOKEN_KEY, token);
                hdrMaster.textContent = data.master_name || "Майстер";
                otpInput.value = "";
                showDashboard();
                await refreshAll();
                showToast("Вхід виконано успішно");
            }} catch (err) {{
                loginNotice.innerHTML = '<div class="notice notice--err">' + escapeHtml(err.message) + '</div>';
            }} finally {{
                btn.disabled = false;
                btn.textContent = "Увійти в кабінет";
            }}
        }});

        hdrLogout.addEventListener("click", async () => {{
            try {{ await apiExec("auth_logout", {{}}); }} catch (_e) {{}}
            handleSessionExpired("");
            loginNotice.innerHTML = '<div class="notice notice--ok">Ви вийшли з вебадмінки.</div>';
        }});

        hdrRefresh.addEventListener("click", () => refreshAll(true));

        // Tabs switching
        document.querySelectorAll(".tab-btn").forEach(btn => {{
            btn.addEventListener("click", () => {{
                const target = btn.getAttribute("data-tab");
                document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("is-active"));
                btn.classList.add("is-active");
                document.querySelectorAll(".tab-pane").forEach(p => p.hidden = (p.id !== "tab-" + target));
            }});
        }});

        // Appointment filters
        document.querySelectorAll("#apt-filters .pill-btn").forEach(btn => {{
            btn.addEventListener("click", () => {{
                aptFilter = btn.getAttribute("data-filter");
                document.querySelectorAll("#apt-filters .pill-btn").forEach(b => b.classList.remove("is-active"));
                btn.classList.add("is-active");
                renderAppointments();
            }});
        }});

        async function refreshAll(notify) {{
            try {{
                const nowParts = INIT.today.split("-");
                const monthStart = nowParts[0] + "-" + nowParts[1] + "-01";
                const monthEnd = nowParts[0] + "-" + nowParts[1] + "-31";

                const [syncData, schedData, finData, wlData] = await Promise.all([
                    apiExec("sync", {{ since: "1970-01-01T00:00:00.000Z", force_full: true }}),
                    apiExec("schedule_get", {{}}),
                    apiExec("finance_report", {{ from_date: monthStart, to_date: monthEnd }}).catch(() => null),
                    apiExec("waiting_list_get", {{}}).catch(() => [])
                ]);

                store.appointments = (syncData.appointments || []).filter(a => !a.deleted);
                store.clients = (syncData.clients || []).filter(c => !c.deleted);
                store.services = (syncData.services || []).filter(s => !s.deleted);
                store.reviews = (syncData.reviews || []).filter(r => !r.deleted);
                store.settings = syncData.settings || {{}};
                if (syncData.masters && syncData.masters.length) {{
                    const activeM = syncData.masters.find(m => !m.deleted);
                    if (activeM) {{
                        masterId = activeM.id;
                        store.master = activeM;
                        hdrMaster.textContent = activeM.name;
                    }}
                }}
                store.schedules = (schedData && schedData.schedules) || [];
                store.exceptions = (schedData && schedData.exceptions) || [];
                store.finance = finData;
                store.waitlist = wlData || [];

                renderAll();
                if (notify) showToast("Дані оновлено");
            }} catch (err) {{
                if (err.message !== "UNAUTHORIZED") showToast(err.message);
            }}
        }}

        function statusLabel(st) {{
            switch (st) {{
                case "CONFIRMED": return ["Підтверджено", "badge--confirmed"];
                case "COMPLETED": return ["Виконано", "badge--completed"];
                case "CANCELLED_BY_CLIENT":
                case "CANCELLED_BY_MASTER": return ["Скасовано", "badge--cancelled"];
                default: return ["Очікує", "badge--pending"];
            }}
        }}

        function renderAppointments() {{
            const box = document.getElementById("apt-list");
            const filtered = store.appointments.filter(a => {{
                if (aptFilter === "today") return a.date === INIT.today;
                if (aptFilter === "pending") return a.status === "PENDING";
                if (aptFilter === "upcoming") return a.date >= INIT.today && !a.status.startsWith("CANCELLED");
                return true;
            }}).sort((x, y) => (x.date + x.start_time).localeCompare(y.date + y.start_time));

            if (!filtered.length) {{
                box.innerHTML = '<div class="panel" style="color: var(--color-muted);">За вибраним фільтром записів немає.</div>';
                return;
            }}

            box.innerHTML = filtered.map(a => {{
                const [lbl, cls] = statusLabel(a.status);
                const receiptBtn = a.receipt_photo_url
                    ? '<button type="button" class="btn--quiet" data-receipt="' + escapeHtml(a.id) + '">Чек (' + Math.round(a.deposit_amount || 0) + ' грн)</button>'
                    : '';
                let actions = "";
                if (a.status === "PENDING") {{
                    actions =
                        '<button type="button" class="btn--quiet btn--ok" data-apt-st="CONFIRMED" data-apt-id="' + escapeHtml(a.id) + '">Підтвердити</button>' +
                        '<button type="button" class="btn--quiet btn--danger" data-apt-st="CANCELLED_BY_MASTER" data-apt-id="' + escapeHtml(a.id) + '">Відхилити</button>';
                }} else if (a.status === "CONFIRMED") {{
                    actions =
                        '<button type="button" class="btn--quiet btn--ok" data-apt-st="COMPLETED" data-apt-id="' + escapeHtml(a.id) + '">Виконано</button>' +
                        '<button type="button" class="btn--quiet btn--danger" data-apt-st="CANCELLED_BY_MASTER" data-apt-id="' + escapeHtml(a.id) + '">Скасувати</button>';
                }}
                return (
                    '<div class="apt-card">' +
                        '<div>' +
                            '<div class="apt-title"><span class="num">' + escapeHtml(a.date) + ' · ' + escapeHtml(a.start_time) + ' - ' + escapeHtml(a.end_time) + '</span> <span class="badge ' + cls + '">' + lbl + '</span></div>' +
                            '<div class="apt-sub">' + escapeHtml(a.service_title || "Послуга") + ' · <strong>' + escapeHtml(a.client_name || "Клієнт") + '</strong> (' + escapeHtml(a.client_phone || "без телефону") + ')</div>' +
                            '<div class="apt-sub num">Сума: ' + Math.round(a.total_price || 0) + ' грн</div>' +
                        '</div>' +
                        '<div class="apt-actions">' + receiptBtn + actions + '</div>' +
                    '</div>'
                );
            }}).join("");

            box.querySelectorAll("[data-apt-st]").forEach(btn => {{
                btn.addEventListener("click", async () => {{
                    const id = btn.getAttribute("data-apt-id");
                    const st = btn.getAttribute("data-apt-st");
                    btn.disabled = true;
                    try {{
                        await apiExec("appointment_update_status", {{ appointment_id: id, status: st }});
                        showToast("Статус запису оновлено");
                        await refreshAll();
                    }} catch (err) {{
                        showToast(err.message);
                        btn.disabled = false;
                    }}
                }});
            }});

            box.querySelectorAll("[data-receipt]").forEach(btn => {{
                btn.addEventListener("click", () => {{
                    const id = btn.getAttribute("data-receipt");
                    const apt = store.appointments.find(x => x.id === id);
                    if (apt && apt.receipt_photo_url) {{
                        const wrap = document.getElementById("receipt-img-wrap");
                        wrap.innerHTML = "";
                        const img = document.createElement("img");
                        img.src = apt.receipt_photo_url;
                        img.alt = "Чек оплати";
                        img.style.cssText = "width:100%;border-radius:8px;border:1px solid var(--color-rule);";
                        wrap.appendChild(img);
                        document.getElementById("receipt-modal").hidden = false;
                    }}
                }});
            }});
        }}

        function renderWaitlist() {{
            const box = document.getElementById("waitlist-box");
            if (!store.waitlist.length) {{
                box.innerHTML = '<p style="color: var(--color-muted); margin: 0;">Активних заявок у листі очікування немає.</p>';
                return;
            }}
            box.innerHTML = '<div class="apt-list">' + store.waitlist.map(w => (
                '<div class="apt-card">' +
                    '<div>' +
                        '<div class="apt-title"><span class="num">' + escapeHtml(w.preferred_date) + '</span> · ' + escapeHtml(w.client_name) + ' (' + escapeHtml(w.client_phone || "без телефону") + ')</div>' +
                        '<div class="apt-sub">' + escapeHtml(w.service_title || "Будь-яка послуга") + '</div>' +
                    '</div>' +
                    '<button type="button" class="btn--quiet" data-wl-close="' + escapeHtml(w.id) + '">Закрити заявку</button>' +
                '</div>'
            )).join("") + '</div>';

            box.querySelectorAll("[data-wl-close]").forEach(btn => {{
                btn.addEventListener("click", async () => {{
                    const id = btn.getAttribute("data-wl-close");
                    try {{
                        await apiExec("waiting_list_close", {{ id }});
                        showToast("Заявку закрито");
                        await refreshAll();
                    }} catch (err) {{
                        showToast(err.message);
                    }}
                }});
            }});
        }}

        function renderServices() {{
            const tbody = document.getElementById("srv-tbody");
            const modalSrv = document.getElementById("new-apt-srv");
            modalSrv.innerHTML = "";
            store.services.filter(s => s.is_active).forEach(s => {{
                const opt = document.createElement("option");
                opt.value = s.id;
                opt.textContent = s.title + " (" + Math.round(s.price) + " грн)";
                modalSrv.appendChild(opt);
            }});

            tbody.innerHTML = store.services.map(s => (
                '<tr>' +
                    '<td><strong>' + escapeHtml(s.title) + '</strong></td>' +
                    '<td><input class="input num" style="width:95px" type="number" value="' + Math.round(s.price) + '" data-srv-price="' + escapeHtml(s.id) + '"></td>' +
                    '<td class="num">' + s.duration_minutes + ' + ' + s.buffer_minutes + ' хв</td>' +
                    '<td>' + (s.is_active ? '<span class="badge badge--completed">Активна</span>' : '<span class="badge badge--cancelled">Прихована</span>') + '</td>' +
                    '<td style="display:flex; gap:6px; flex-wrap:wrap;">' +
                        '<button type="button" class="btn--quiet" data-srv-save="' + escapeHtml(s.id) + '">Зберегти ціну</button>' +
                        '<button type="button" class="btn--quiet" data-srv-toggle="' + escapeHtml(s.id) + '">' + (s.is_active ? 'Сховати' : 'Показати') + '</button>' +
                        '<button type="button" class="btn--quiet btn--danger" data-srv-del="' + escapeHtml(s.id) + '">Видалити</button>' +
                    '</td>' +
                '</tr>'
            )).join("");

            tbody.querySelectorAll("[data-srv-save]").forEach(btn => {{
                btn.addEventListener("click", async () => {{
                    const id = btn.getAttribute("data-srv-save");
                    const val = tbody.querySelector('[data-srv-price="' + id + '"]').value;
                    try {{
                        await apiExec("service_update", {{ service_id: id, price: parseFloat(val) }});
                        showToast("Ціну оновлено");
                        await refreshAll();
                    }} catch (err) {{ showToast(err.message); }}
                }});
            }});
            tbody.querySelectorAll("[data-srv-toggle]").forEach(btn => {{
                btn.addEventListener("click", async () => {{
                    const id = btn.getAttribute("data-srv-toggle");
                    const srv = store.services.find(x => x.id === id);
                    try {{
                        await apiExec("service_update", {{ service_id: id, is_active: !(srv && srv.is_active) }});
                        showToast("Видимість оновлено");
                        await refreshAll();
                    }} catch (err) {{ showToast(err.message); }}
                }});
            }});
            tbody.querySelectorAll("[data-srv-del]").forEach(btn => {{
                btn.addEventListener("click", async () => {{
                    const id = btn.getAttribute("data-srv-del");
                    if (!confirm("Видалити послугу з прайсу?")) return;
                    try {{
                        await apiExec("service_delete", {{ service_id: id }});
                        showToast("Послугу видалено");
                        await refreshAll();
                    }} catch (err) {{ showToast(err.message); }}
                }});
            }});
        }}

        function renderSchedule() {{
            const tbody = document.getElementById("sched-tbody");
            const byDow = {{}};
            store.schedules.forEach(s => {{ byDow[s.day_of_week] = s; }});

            tbody.innerHTML = DAYS_UA.map((name, dow) => {{
                const s = byDow[dow] || {{ day_of_week: dow, is_working_day: dow < 5, start_time: "09:00", end_time: "19:00", slot_step_minutes: 30 }};
                return (
                    '<tr data-dow="' + dow + '">' +
                        '<td><strong>' + name + '</strong></td>' +
                        '<td><input type="checkbox" class="sch-work" ' + (s.is_working_day ? 'checked' : '') + '></td>' +
                        '<td><input type="time" class="input num sch-start" value="' + escapeHtml(padTime(s.start_time)) + '"></td>' +
                        '<td><input type="time" class="input num sch-end" value="' + escapeHtml(padTime(s.end_time)) + '"></td>' +
                        '<td><input type="number" class="input num sch-step" min="15" step="15" style="width:82px" value="' + (s.slot_step_minutes || 30) + '"></td>' +
                    '</tr>'
                );
            }}).join("");

            const excBox = document.getElementById("exc-list");
            if (!store.exceptions.length) {{
                excBox.innerHTML = '<p style="color: var(--color-muted); margin: 0;">Винятків на дати поки немає.</p>';
            }} else {{
                excBox.innerHTML = '<div class="apt-list">' + store.exceptions.map(ex => (
                    '<div class="apt-card">' +
                        '<div>' +
                            '<div class="apt-title num">' + escapeHtml(ex.date) + '</div>' +
                            '<div class="apt-sub">' + (ex.is_day_off ? 'Вихідний день' : ('Години: ' + escapeHtml(ex.start_time) + ' - ' + escapeHtml(ex.end_time))) + ' · ' + escapeHtml(ex.reason || "") + '</div>' +
                        '</div>' +
                        '<button type="button" class="btn--quiet btn--danger" data-exc-del="' + escapeHtml(ex.id) + '">Прибрати</button>' +
                    '</div>'
                )).join("") + '</div>';

                excBox.querySelectorAll("[data-exc-del]").forEach(btn => {{
                    btn.addEventListener("click", async () => {{
                        const id = btn.getAttribute("data-exc-del");
                        try {{
                            await apiExec("schedule_exception_delete", {{ id }});
                            showToast("Виняток видалено");
                            await refreshAll();
                        }} catch (err) {{ showToast(err.message); }}
                    }});
                }});
            }}
        }}

        function renderClientsAndReviews() {{
            const q = (document.getElementById("client-search").value || "").trim().toLowerCase();
            const tbody = document.getElementById("clients-tbody");
            const filtered = store.clients.filter(c => {{
                if (!q) return true;
                return (c.first_name + " " + (c.last_name || "") + " " + c.phone).toLowerCase().includes(q);
            }});

            tbody.innerHTML = filtered.map(c => (
                '<tr>' +
                    '<td><strong>' + escapeHtml((c.first_name + " " + (c.last_name || "")).trim()) + '</strong>' + (c.is_blacklisted ? ' <span class="badge badge--cancelled">No-Show</span>' : '') + '</td>' +
                    '<td class="num">' + escapeHtml(c.phone || "") + '</td>' +
                    '<td class="num">Візитів: ' + (c.total_visits || 0) + ' · Витрачено: ' + Math.round(c.total_spent || 0) + ' грн</td>' +
                    '<td>' + escapeHtml(c.notes || "") + '</td>' +
                    '<td>' +
                        '<select class="select num" style="width:88px" data-cl-disc="' + escapeHtml(c.id) + '">' +
                            [0, 5, 10, 15].map(d => '<option value="' + d + '" ' + ((c.discount_percent || 0) === d ? 'selected' : '') + '>' + d + '%</option>').join("") +
                        '</select>' +
                    '</td>' +
                '</tr>'
            )).join("");

            tbody.querySelectorAll("[data-cl-disc]").forEach(sel => {{
                sel.addEventListener("change", async () => {{
                    const id = sel.getAttribute("data-cl-disc");
                    try {{
                        await apiExec("client_update", {{ client_id: id, discount_percent: parseInt(sel.value, 10) }});
                        showToast("Знижку клієнта збережено");
                        await refreshAll();
                    }} catch (err) {{ showToast(err.message); }}
                }});
            }});

            const revBox = document.getElementById("reviews-list");
            if (!store.reviews.length) {{
                revBox.innerHTML = '<p style="color: var(--color-muted); margin: 0;">Відгуків поки немає.</p>';
            }} else {{
                revBox.innerHTML = store.reviews.map(r => (
                    '<div class="apt-card">' +
                        '<div>' +
                            '<div class="apt-title">' + escapeHtml(r.client_name || "Клієнт") + ' · <span class="num">' + r.rating + '/5</span> ' +
                                (r.is_published ? '<span class="badge badge--completed">На сайті</span>' : '<span class="badge badge--cancelled">Приховано</span>') +
                            '</div>' +
                            '<div class="apt-sub">' + escapeHtml(r.service_title || "Манікюр") + ': «' + escapeHtml(r.comment || "Без тексту") + '»</div>' +
                        '</div>' +
                        '<button type="button" class="btn--quiet" data-rev-id="' + escapeHtml(r.id) + '" data-rev-pub="' + (r.is_published ? '0' : '1') + '">' +
                            (r.is_published ? 'Приховати' : 'Опублікувати') +
                        '</button>' +
                    '</div>'
                )).join("");

                revBox.querySelectorAll("[data-rev-id]").forEach(btn => {{
                    btn.addEventListener("click", async () => {{
                        const id = btn.getAttribute("data-rev-id");
                        const pub = btn.getAttribute("data-rev-pub") === "1";
                        try {{
                            await apiExec("review_moderate", {{
                                review_id: id,
                                status: pub ? "APPROVED" : "REJECTED",
                                is_published: pub
                            }});
                            showToast("Видимість відгуку оновлено");
                            await refreshAll();
                        }} catch (err) {{ showToast(err.message); }}
                    }});
                }});
            }}
        }}

        function renderFinanceAndSettings() {{
            const kpis = document.getElementById("fin-kpis");
            const f = store.finance || {{ gross_revenue: 0, total_expenses: 0, net_profit: 0, average_check: 0 }};
            kpis.innerHTML =
                '<div class="kpi-card"><div class="kpi-label">Чистий прибуток</div><div class="kpi-val num" style="color:var(--color-ok)">' + Math.round(f.net_profit || 0) + ' грн</div></div>' +
                '<div class="kpi-card"><div class="kpi-label">Виручка (послуги)</div><div class="kpi-val num">' + Math.round(f.gross_revenue || 0) + ' грн</div></div>' +
                '<div class="kpi-card"><div class="kpi-label">Витрати й матеріали</div><div class="kpi-val num" style="color:var(--color-err)">' + Math.round(f.total_expenses || 0) + ' грн</div></div>' +
                '<div class="kpi-card"><div class="kpi-label">Середній чек</div><div class="kpi-val num">' + Math.round(f.average_check || 0) + ' грн</div></div>';

            const m = store.master || {{}};
            document.getElementById("m-name").value = m.name || "";
            document.getElementById("m-spec").value = m.specialization || "";
            document.getElementById("m-phone").value = m.phone || "";
            document.getElementById("m-tg").value = m.telegram_chat_id ? String(m.telegram_chat_id) : "";

            const st = store.settings || {{}};
            document.getElementById("st-name").value = st.studio_name || "";
            document.getElementById("st-phone").value = st.phone || "";
            document.getElementById("st-addr").value = st.address || "";
            document.getElementById("st-insta").value = st.instagram || "";
            let depMode = st.deposit_mode || "NONE";
            if ((st.deposit_required || "").toLowerCase() === "true") depMode = "ALL";
            document.getElementById("st-dep-mode").value = depMode;
            document.getElementById("st-dep-amt").value = st.deposit_amount || "200";
            document.getElementById("st-card").value = st.card_details || "";
            document.getElementById("st-jar").value = st.jar_link || "";
            document.getElementById("st-tg-notify").value = (st.notify_master_telegram || "true").toLowerCase() === "false" ? "false" : "true";
        }}

        function renderAll() {{
            renderAppointments();
            renderWaitlist();
            renderServices();
            renderSchedule();
            renderClientsAndReviews();
            renderFinanceAndSettings();
        }}

        // Handlers: create service
        document.getElementById("add-srv-form").addEventListener("submit", async (e) => {{
            e.preventDefault();
            try {{
                await apiExec("service_create", {{
                    category_id: document.getElementById("srv-cat").value,
                    title: document.getElementById("srv-title").value.trim(),
                    price: parseFloat(document.getElementById("srv-price").value),
                    duration_minutes: parseInt(document.getElementById("srv-dur").value, 10),
                    buffer_minutes: parseInt(document.getElementById("srv-buf").value, 10)
                }});
                document.getElementById("srv-title").value = "";
                showToast("Послугу додано");
                await refreshAll();
            }} catch (err) {{ showToast(err.message); }}
        }});

        // Handlers: save weekly schedule
        document.getElementById("btn-save-schedule").addEventListener("click", async () => {{
            const days = [];
            document.querySelectorAll("#sched-tbody tr").forEach(tr => {{
                days.push({{
                    day_of_week: parseInt(tr.getAttribute("data-dow"), 10),
                    is_working_day: tr.querySelector(".sch-work").checked,
                    start_time: tr.querySelector(".sch-start").value || "09:00",
                    end_time: tr.querySelector(".sch-end").value || "19:00",
                    slot_step_minutes: parseInt(tr.querySelector(".sch-step").value, 10) || 30
                }});
            }});
            try {{
                await apiExec("schedule_update", {{ master_id: masterId, days }});
                showToast("Тижневий графік збережено");
                await refreshAll();
            }} catch (err) {{ showToast(err.message); }}
        }});

        // Exception form toggle & submit
        document.getElementById("exc-off").addEventListener("change", (e) => {{
            document.getElementById("exc-hours-box").hidden = (e.target.value === "true");
        }});
        document.getElementById("exc-form").addEventListener("submit", async (e) => {{
            e.preventDefault();
            const isOff = document.getElementById("exc-off").value === "true";
            try {{
                await apiExec("schedule_exception_add", {{
                    master_id: masterId,
                    date: document.getElementById("exc-date").value,
                    is_day_off: isOff,
                    start_time: isOff ? null : document.getElementById("exc-start").value,
                    end_time: isOff ? null : document.getElementById("exc-end").value,
                    reason: document.getElementById("exc-reason").value.trim()
                }});
                showToast("Виняток у графіку збережено");
                await refreshAll();
            }} catch (err) {{ showToast(err.message); }}
        }});

        // Client search
        document.getElementById("client-search").addEventListener("input", renderClientsAndReviews);

        // Master profile save
        document.getElementById("master-form").addEventListener("submit", async (e) => {{
            e.preventDefault();
            const mName = document.getElementById("m-name").value.trim();
            if (!mName) {{
                showToast("Вкажіть імʼя майстра");
                return;
            }}
            try {{
                await apiExec("master_update", {{
                    master_id: masterId,
                    name: mName,
                    specialization: document.getElementById("m-spec").value.trim(),
                    phone: document.getElementById("m-phone").value.trim(),
                    telegram_chat_id: document.getElementById("m-tg").value.trim()
                }});
                showToast("Профіль майстра оновлено");
                await refreshAll();
            }} catch (err) {{ showToast(err.message); }}
        }});

        // Studio settings save
        document.getElementById("settings-form").addEventListener("submit", async (e) => {{
            e.preventDefault();
            const depMode = document.getElementById("st-dep-mode").value;
            try {{
                await apiExec("settings_update", {{
                    settings: {{
                        studio_name: document.getElementById("st-name").value.trim(),
                        phone: document.getElementById("st-phone").value.trim(),
                        address: document.getElementById("st-addr").value.trim(),
                        instagram: document.getElementById("st-insta").value.trim(),
                        deposit_mode: depMode,
                        deposit_required: depMode === "ALL" ? "true" : "false",
                        deposit_amount: document.getElementById("st-dep-amt").value.trim(),
                        card_details: document.getElementById("st-card").value.trim(),
                        jar_link: document.getElementById("st-jar").value.trim(),
                        notify_master_telegram: document.getElementById("st-tg-notify").value
                    }}
                }});
                showToast("Налаштування кабінету збережено");
                await refreshAll();
            }} catch (err) {{ showToast(err.message); }}
        }});

        // Create appointment modal
        const aptModal = document.getElementById("apt-modal");
        document.getElementById("btn-open-create-apt").addEventListener("click", () => {{ aptModal.hidden = false; }});
        document.getElementById("btn-close-apt-modal").addEventListener("click", () => {{ aptModal.hidden = true; }});
        document.getElementById("create-apt-form").addEventListener("submit", async (e) => {{
            e.preventDefault();
            try {{
                await apiExec("appointment_create", {{
                    master_id: masterId,
                    service_id: document.getElementById("new-apt-srv").value,
                    date: document.getElementById("new-apt-date").value,
                    start_time: document.getElementById("new-apt-time").value,
                    client_name: document.getElementById("new-apt-name").value.trim(),
                    client_phone: document.getElementById("new-apt-phone").value.trim(),
                    status: "CONFIRMED"
                }});
                aptModal.hidden = true;
                document.getElementById("new-apt-name").value = "";
                document.getElementById("new-apt-phone").value = "";
                showToast("Запис створено");
                await refreshAll();
            }} catch (err) {{ showToast(err.message); }}
        }});

        document.getElementById("btn-close-receipt").addEventListener("click", () => {{
            document.getElementById("receipt-modal").hidden = true;
        }});

        // Restore saved session on load
        if (token) {{
            showDashboard();
            refreshAll();
        }}
    }})();
    </script>
</body>
</html>"""
