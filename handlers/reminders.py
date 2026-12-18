import asyncio
from datetime import date, timedelta
from database.db import get_session
from database.models import User, Pet, Vaccination, Medication


def build_reminder_text(session, user_id: int):
    today = date.today()
    lines = []

    vaccinations = (
        session.query(Vaccination)
        .join(Pet)
        .filter(Pet.owner_id == user_id)
        .all()
    )

    latest_vaccinations = {}
    for v in vaccinations:
        key = (v.pet_id, v.vaccine_type)
        if key not in latest_vaccinations or v.date > latest_vaccinations[key].date:
            latest_vaccinations[key] = v

    vac_lines = []
    for v in latest_vaccinations.values():
        next_date = v.date + timedelta(days=365)
        days_left = (next_date - today).days
        if days_left <= 30:
            if days_left < 0:
                status = f"просрочено на {abs(days_left)} дн."
            else:
                status = f"осталось {days_left} дн."
            vac_lines.append(
                f"- {v.pet.name}: {v.vaccine_type} — следующая дата "
                f"{next_date.strftime('%d.%m.%Y')} ({status})"
            )

    medications = (
        session.query(Medication)
        .join(Pet)
        .filter(Pet.owner_id == user_id)
        .all()
    )
    med_lines = []
    for m in medications:
        if m.start_date <= today <= m.end_date:
            med_lines.append(
                f"- {m.pet.name}: {m.name}\n"
                f"{m.frequency}, до {m.end_date.strftime('%d.%m.%Y')}"
            )

    if vac_lines:
        lines.append("Прививки:")
        lines.extend(vac_lines)
    if med_lines:
        if lines:
            lines.append("")
        lines.append("Лекарства:")
        lines.extend(med_lines)

    if not lines:
        return None

    header = f"Напоминания на сегодня ({today.strftime('%d.%m.%Y')}):\n\n"
    return header + "\n".join(lines)


async def send_daily_reminders(bot):
    while True:
        session = get_session()
        try:
            users = session.query(User).all()
            for user in users:
                text = build_reminder_text(session, user.id)
                if text:
                    try:
                        await bot.send_message(chat_id=user.id, text=text)
                    except Exception:
                        pass
        finally:
            session.close()

        await asyncio.sleep(24 * 60 * 60)