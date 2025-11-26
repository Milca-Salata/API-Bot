import requests
import os
import time
from dotenv import load_dotenv
from datetime import datetime

load_dotenv(".env")

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TEMPO_TOKEN = os.getenv("TEMPO_TOKEN")

BASE_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"

last_update_id = 0


def get_updates():
    """Pega todas as novas mensagens desde o último update."""
    global last_update_id

    resp = requests.get(
        f"{BASE_URL}/getUpdates",
        params={"offset": last_update_id + 1}
    ).json()

    if "result" in resp and resp["result"]:
        return resp["result"]

    return []


def send_message(chat_id, text):
    """Envia mensagem para o usuário."""
    requests.post(f"{BASE_URL}/sendMessage", data={"chat_id": chat_id, "text": text})


def get_weather(city):
    """Busca o clima de uma cidade usando OpenWeatherMap."""
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": TEMPO_TOKEN,
        "lang": "pt_br",
        "units": "metric"
    }

    r = requests.get(url, params=params).json()

    # SE NÃO FOR CIDADE
    if str(r.get("cod")) == "404":
        return None

    # Dados principais
    temp = r["main"]["temp"]
    sens = r["main"]["feels_like"]
    hum = r["main"]["humidity"]
    desc = r["weather"][0]["description"].capitalize()
    wind_speed = r["wind"]["speed"]
    clouds = r["clouds"]["all"]
    visibility = r.get("visibility", 0) / 1000
    sunrise = datetime.fromtimestamp(r["sys"]["sunrise"]).strftime("%H:%M")
    sunset = datetime.fromtimestamp(r["sys"]["sunset"]).strftime("%H:%M")

    resposta = (
        f"🌤 *Clima em {city.title()}*\n\n"
        f"🌡 Temperatura: {temp}°C\n"
        f"🤔 Sensação térmica: {sens}°C\n"
        f"💧 Umidade: {hum}%\n"
        f"📌 Condição: {desc}\n"
        f"🌬 Vento: {wind_speed} m/s\n"
        f"☁️ Nuvens: {clouds}%\n"
        f"👁 Visibilidade: {visibility} km\n"
        f"🌅 Nascer do sol: {sunrise}\n"
        f"🌇 Pôr do sol: {sunset}"
    )

    return resposta


print("Bot rodando, então está tudo certo!")


while True:
    updates = get_updates()

    for update in updates:
        update_id = update["update_id"]

        # Ignora updates sem message
        if "message" not in update:
            last_update_id = update_id
            continue

        message = update["message"]
        chat_id = message["chat"]["id"]

        # Se não tiver texto
        if "text" not in message:
            send_message(chat_id, "Por favor, envie apenas o nome da cidade em texto.")
            last_update_id = update_id
            continue

        # Caso seja mensagem de texto normal
        text = message["text"].strip()

        clima = get_weather(text)

        if clima:
            send_message(chat_id, clima)
        else:
            send_message(chat_id, "Cidade inválida! Digite o nome correto da cidade.")

        last_update_id = update_id

    time.sleep(1)