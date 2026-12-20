import json
from pathlib import Path

from switchbot import SwitchBotAPI

OUTPUT_PATH = Path(__file__).resolve().parent / "device_list.json"


def main() -> None:
    bot = SwitchBotAPI()
    device_list = bot.get_device_list()

    OUTPUT_PATH.write_text(
        json.dumps(device_list, indent=4, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()