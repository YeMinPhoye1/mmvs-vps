"""MM Video Saver. Invoke alongside the installed bot, using its Python environment."""
import sys
sys.dont_write_bytecode=True
import argparse
from pathlib import Path
import importlib.util
import hashlib
import shutil
import types

from upgrade import build

BASE_HASH = '06ba7ca6ec225cc9f2c7cfadadf8ec1057bc87ef12355c3ca5efcd211b7c46af'


def main():
    parser = argparse.ArgumentParser(description='Use the original Bot working directory.')
    parser.add_argument('action',choices=['check','run','export'])
    parser.add_argument('--bot',type=Path,default=Path('bot.py'))
    args=parser.parse_args()
    path=args.bot.resolve()
    if not path.is_file():
        sys.exit('Run from the bot folder or provide --bot /path/to/bot.py')
    original=path.read_text(encoding='utf-8-sig')
    if hashlib.sha256(original.encode()).hexdigest()!=BASE_HASH:
        print('The local version differs from 82ad783. Checking the required sections.')
    try:
        source=build(original)
        code=compile(source,'<MMVS VPS edition>','exec')
    except (SyntaxError,ValueError) as exc:
        sys.exit('Incompatible bot.py. No files changed. '+str(exc))
    if args.action=='export':
        out=Path(__file__).resolve().with_name('bot_vps.py')
        if out.exists():
            sys.exit('bot_vps.py already exists. No overwrite.')
        with out.open('x',encoding='utf-8') as fp:
            fp.write(source)
        print('Private source copy for review: '+str(out))
        return
    import stream_api, match_music, shared_library
    try:
        import inline_search
    except (OSError, ImportError, ValueError) as exc:
        sys.exit("Check VPS/inline_search.py and VPS/mmvs-search.png. "+str(exc))
    stream_api.MMVS_APP_DIR=str(path.parent)
    if args.action=='check':
        print('Bot and website code OK. Bot was not started.')
        missing = [n for n in ('ffmpeg','ffprobe') if not shutil.which(n)]
        missing += [n for n in ('aiohttp','aiogram','yt_dlp') if not importlib.util.find_spec(n)]
        if missing:
            sys.exit('Check the bot environment. Missing: '+', '.join(missing))
        print('Check OK. No Telegram connection or database changes.')
        return
    sys.path.insert(1,str(path.parent))
    main_mod=types.ModuleType('__main__')
    sys.modules['__main__']=main_mod
    main_mod.__file__=str(path)
    home=Path(__file__).resolve().parents[1]/'Website'/'index.html'
    if home.is_file():
        main_mod.MMVS_WEBSITE=str(home)
    sys.argv=[str(path)]
    print('MM Video Saver - VPS edition',flush=True)
    exec(code,main_mod.__dict__)


if __name__=='__main__':
    if sys.version_info[:2]<(3,11):
        sys.exit('Use Python 3.11 or later.')
    main()
