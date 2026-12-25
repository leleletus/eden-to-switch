"""The program's two languages: L(English, Spanish)."""
import locale, os
code = 'es' if (os.environ.get('LC_ALL') or os.environ.get('LANG') or (locale.getlocale()[0] or '')).lower().startswith(('es', 'spanish')) else 'en'
def L(en, es): return es if code == 'es' else en
