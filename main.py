import asyncio
from src.bot import AudioCoachBot


async def main():
    bot = AudioCoachBot()
    
    try:
        await bot.start()
    except KeyboardInterrupt:
        print("\nОстановка бота...")
    finally:
        await bot.stop()


if __name__ == "__main__":
    asyncio.run(main())
