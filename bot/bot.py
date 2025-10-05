# bot.py
import io
import os

from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.enums import ParseMode
from aiogram import F
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import Message
from aiogram.client.session.aiohttp import AiohttpSession

import asyncio
from docx import Document
from PyPDF2 import PdfReader
from dotenv import load_dotenv
load_dotenv()
API_TOKEN = os.environ.get("API_TOKEN")

bot = Bot(token=API_TOKEN)
dp = Dispatcher()


# ======== /resume ========
@dp.message(Command("resume"))
async def cmd_resume(message: types.Message):
    await message.reply("Отправьте файл резюме в формате PDF или DOCX.")


@dp.message(F.document)
async def handle_document(message: types.Message):
    file = message.document

    if not (file.file_name.endswith(".pdf") or file.file_name.endswith(".docx")):
        await message.reply("Пожалуйста, отправьте файл в формате PDF или DOCX.")
        return

    file_info = await bot.get_file(file.file_id)
    file_bytes = await bot.download_file(file_info.file_path)

    text = ""
    if file.file_name.endswith(".pdf"):
        pdf = PdfReader(io.BytesIO(file_bytes.read()))
        text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    elif file.file_name.endswith(".docx"):
        doc = Document(io.BytesIO(file_bytes.read()))
        text = "\n".join(p.text for p in doc.paragraphs)

    if not text.strip():
        await message.reply("Не удалось извлечь текст из файла 😔")
        return

    await message.reply(f"📄 Текст резюме:\n\n{text[:2000]}", parse_mode=ParseMode.HTML)


# ======== /search ========
@dp.message(Command("search"))
async def cmd_search(message: types.Message):
    vacancies = [
        ("Python Developer", "Компания X — от 120 000 ₽"),
        ("Data Analyst", "Компания Y — от 100 000 ₽"),
        ("ML Engineer", "Компания Z — от 150 000 ₽"),
    ]

    kb = InlineKeyboardBuilder()
    for title, desc in vacancies:
        kb.row(InlineKeyboardButton(text=title, callback_data=f"vac_{title}"))

    text = "\n\n".join([f"💼 <b>{title}</b>\n{desc}" for title, desc in vacancies])
    await message.reply(text, reply_markup=kb.as_markup(), parse_mode=ParseMode.HTML)


@dp.callback_query(F.data.startswith("vac_"))
async def callback_vacancy(callback: types.CallbackQuery):
    vac_name = callback.data[4:]
    await callback.message.answer(f"Вы выбрали вакансию: {vac_name}")


# ======== Запуск ========
async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
