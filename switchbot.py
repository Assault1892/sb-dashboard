import base64
import hashlib
import hmac
import os
from pathlib import Path
import time
import uuid

from dotenv import load_dotenv
import requests

# MARK: - Constants

API_BASE_URL = "https://api.switch-bot.com"
DEFAULT_TIMEOUT = 10.0
ENV_FILE = Path(__file__).resolve().parent / ".env"


# MARK: - Exceptions


class SwitchBotAPIError(Exception):
    """SwitchBot APIがエラーレスポンスを返した場合の例外"""


# MARK: - Credentials


def load_credentials(
    access_token: str | None = None,
    secret_key: str | None = None,
    env_path: Path | str | None = ENV_FILE,
) -> tuple[str, str]:
    """
    認証情報を引数または環境変数（必要に応じて .env）から解決して返す
    """
    if (access_token is None or secret_key is None) and env_path is not None:
        load_dotenv(env_path)

    resolved_token = (
        access_token
        if access_token is not None
        else os.getenv("SWITCHBOT_ACCESS_TOKEN")
    )
    resolved_secret = (
        secret_key
        if secret_key is not None
        else os.getenv("SWITCHBOT_SECRET_KEY")
    )

    missing = []
    if not resolved_token:
        missing.append("SWITCHBOT_ACCESS_TOKEN")
    if not resolved_secret:
        missing.append("SWITCHBOT_SECRET_KEY")
    if missing:
        raise ValueError(
            f"Missing required SwitchBot credential(s): {', '.join(missing)}"
        )

    return resolved_token, resolved_secret


# MARK: - Client


class SwitchBotAPI:
    def __init__(
        self,
        access_token: str | None = None,
        secret_key: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ):
        self.access_token, self.secret_key = load_credentials(
            access_token=access_token,
            secret_key=secret_key,
        )
        self.timeout = timeout

    def generate_request_headers(self) -> dict[str, str]:
        """
        SwitchBot API用のリクエストヘッダーを生成する
        """
        nonce = str(uuid.uuid4())
        t = int(round(time.time() * 1000))
        string_to_sign = f"{self.access_token}{t}{nonce}".encode("utf-8")
        secret = self.secret_key.encode("utf-8")

        sign = base64.b64encode(
            hmac.new(
                secret,
                msg=string_to_sign,
                digestmod=hashlib.sha256,
            ).digest()
        )

        return {
            "Authorization": self.access_token,
            "Content-Type": "application/json",
            "charset": "utf-8",
            "t": str(t),
            "sign": sign.decode("utf-8"),
            "nonce": nonce,
        }

    def get_device_list(self) -> dict:
        """SwitchBotのデバイス一覧を取得してdictで返す"""
        url = f"{API_BASE_URL}/v1.1/devices"

        r = requests.get(
            url,
            headers=self.generate_request_headers(),
            timeout=self.timeout,
        )
        r.raise_for_status()

        data = r.json()
        status_code = data.get("statusCode")
        if status_code != 100:
            message = data.get("message", "Unknown error")
            raise SwitchBotAPIError(
                f"SwitchBot API error (statusCode={status_code}): {message}"
            )

        return data["body"]