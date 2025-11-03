import asyncio
import argparse
import logging
import aioshutil
from aiopath import AsyncPath

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

arg_parser = argparse.ArgumentParser(description="Asynchronous File Sorter")
arg_parser.add_argument("source", type=str, help="Source folder with files to sort")
arg_parser.add_argument("output", type=str, help="Destination folder for sorted files")


async def copy_file(file_path: AsyncPath, output_folder: AsyncPath) -> None:
    try:
        extension = file_path.suffix[1:] if file_path.suffix else "no_extension"

        target_folder = output_folder / extension
        await target_folder.mkdir(parents=True, exist_ok=True)
        target_path = target_folder / file_path.name

        await aioshutil.copyfile(file_path, target_path)

        logger.info(f"Copied: {file_path.name} -> {extension}/")

    except Exception as e:
        logger.error(f"Error copying file {file_path}: {e}")


async def read_folder(source_folder: AsyncPath) -> list[AsyncPath]:
    files = []

    try:
        async for item in source_folder.iterdir():
            if await item.is_dir():
                # Recursively read subdirectories
                subfiles = await read_folder(item)
                files.extend(subfiles)
            elif await item.is_file():
                files.append(item)

    except Exception as e:
        logger.error(f"Error reading folder {source_folder}: {e}")

    return files


async def main():
    args = arg_parser.parse_args()

    source_folder = AsyncPath(args.source)
    output_folder = AsyncPath(args.output)

    if not await source_folder.exists():
        logger.error(f"Source folder does not exist: {source_folder}")
        return

    if not await source_folder.is_dir():
        logger.error(f"Source path is not a directory: {source_folder}")
        return

    await output_folder.mkdir(parents=True, exist_ok=True)

    logger.info(f"Starting file sorting from {source_folder} to {output_folder}")

    files = await read_folder(source_folder)

    tasks = [asyncio.create_task(copy_file(file, output_folder)) for file in files]

    if tasks:
        await asyncio.gather(*tasks)

    logger.info("File sorting completed!")


if __name__ == "__main__":
    asyncio.run(main())
