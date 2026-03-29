from pydantic import PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    NAME: str = 'Payment Service'
    VERSION: str = '0.1.0'
    DESCRIPTION: str = 'Async payment processing microservice'
    API: str = '/api'
    DOCS: str = '/docs'

    DB_USERNAME: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str

    RABBITMQ_HOST: str = 'localhost'
    RABBITMQ_PORT: int = 5672
    RABBITMQ_USER: str = 'guest'
    RABBITMQ_PASSWORD: str = 'guest'

    API_KEY: str

    OUTBOX_POLL_INTERVAL: int = 5
    OUTBOX_BATCH_SIZE: int = 50
    WEBHOOK_MAX_RETRIES: int = 3
    WEBHOOK_BASE_DELAY: float = 1.0

    PAYMENTS_EXCHANGE: str = 'payments'
    PAYMENTS_QUEUE: str = 'payments.new'
    PAYMENTS_DLQ: str = 'payments.new.dlq'
    PAYMENTS_CONSUMER_RETRIES: int = 3

    @property
    def db_url(self) -> str:
        return str(
            PostgresDsn.build(
                scheme='postgresql+asyncpg',
                username=self.DB_USERNAME,
                password=self.DB_PASSWORD,
                host=self.DB_HOST,
                port=self.DB_PORT,
                path=self.DB_NAME,
            )
        )

    @property
    def rabbitmq_url(self) -> str:
        return f'amqp://{self.RABBITMQ_USER}:{self.RABBITMQ_PASSWORD}@{self.RABBITMQ_HOST}:{self.RABBITMQ_PORT}/'

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        extra='ignore',
        case_sensitive=True,
    )


settings = Settings()
