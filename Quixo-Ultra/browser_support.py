"""Portable Playwright launcher. QUIXO_BROWSER=chromium|firefox|webkit."""
import os
import shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent

def browser_options(playwright, name=None):
    name=name or os.environ.get('QUIXO_BROWSER','chromium')
    if name not in ('chromium','firefox','webkit'):raise ValueError('Invalid QUIXO_BROWSER')
    kind=getattr(playwright,name)
    binary=os.environ.get('QUIXO_'+name.upper())
    if name=='chromium' and not binary and not Path(kind.executable_path).is_file():
        binary=shutil.which('chromium') or shutil.which('chromium-browser') or shutil.which('google-chrome')
    options={'executable_path':binary} if binary else {}
    if name=='chromium' and os.environ.get('QUIXO_NO_SANDBOX')=='1':options['args']=['--no-sandbox']
    return kind,options

def launch(playwright,name=None):
    kind,options=browser_options(playwright,name)
    return kind.launch(**options)

def launch_persistent(playwright,name,profile):
    kind,options=browser_options(playwright,name)
    return kind.launch_persistent_context(str(profile),reduced_motion='reduce',**options)

def screenshot_path(name):
    directory=Path(os.environ.get('QUIXO_SCREENSHOT_DIR',str(ROOT/'screenshots')))
    directory.mkdir(parents=True,exist_ok=True)
    return str(directory/name)
