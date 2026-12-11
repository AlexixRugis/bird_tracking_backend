# Sensor Adapter Service

Принимает бинарные пакеты с трекеров, проверяет CRC-8 каждого сообщения и сохраняет сообщения типа `0x02` в PostgreSQL.

Формат пакета описан в [binary-protocol.md](https://github.com/AlexixRugis/birdtracker/blob/main/docs/protocol/binary-protocol.md) в репозитории прошивки.

## Приём пакетов

| Канал | Куда отправлять | Ответ |
|-------|-----------------|-------|
| HTTP | `POST /api/v1/sensors/binary`, пакет в теле запроса | `{"device_id": "...", "saved_messages": 1}` |
| TCP | порт 9999, один пакет на соединение | `OK <n>` или `ERR <причина>` |
| UDP | порт 9998, один пакет в датаграмме | `OK <n>` или `ERR <причина>` |

`n` — число сохранённых сообщений. TCP и UDP включаются переменными `ENABLE_TCP_SERVER` и `ENABLE_UDP_SERVER`.

```bash
curl -X POST \
     -H "Content-Type: application/octet-stream" \
     --data-binary @packet.bin \
     http://localhost:8002/api/v1/sensors/binary
```

## Чтение данных

`GET /api/v1/sensors/data?internal_id=<device_id>` возвращает координаты устройства.
Необязательные параметры: `date_from`, `date_to`, `limit`, `order` (`asc` или `desc`).

## Подготовка трекера

Трекер подписывает сообщения своим ключом: HMAC-SHA256, см. [messages.md, раздел 2](https://github.com/AlexixRugis/birdtracker/blob/main/docs/protocol/messages.md#идентификатор-и-подпись). Ключ и `device_id` выдаёт команда:

```bash
docker compose -f sensor-adapter-service/docker-compose.yml exec sensor-adapter \
    python -m app.provision                         # случайный свободный device_id
# python -m app.provision --device-id 0a1b2c3d      # заданный device_id
```

Команда сохраняет ключ в базе адаптера и печатает `device_id` (4 байта) и ключ (32 байта) в hex. В трекер оба значения записываются байтами в напечатанном порядке, не числом: `0a1b2c3d` → `0a 1b 2c 3d`. Уже выданный `device_id` второй раз не выдаётся. Если вывод потерян, ключ лежит в таблице `device_keys`.

Проверка подписи при приёме появится вместе с новым форматом пакетов.

## Настройка и запуск

Переменные окружения перечислены в `.env_example`. Запуск и тесты описаны в [README в корне](../README.md).
