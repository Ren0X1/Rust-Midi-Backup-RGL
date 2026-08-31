# -*- coding: utf-8 -*-
"""Textos en espanol / ingles para las herramientas de la carpeta instruments.

El idioma elegido se guarda en .rustmidi_lang, junto a los scripts, para que
tanto el explorador como el script de subida usen el mismo.
"""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
CONF = os.path.join(ROOT, '.rustmidi_lang')
DEFAULT = 'es'


def load_lang():
    try:
        with open(CONF, encoding='utf-8') as f:
            v = f.read().strip().lower()
        if v in ('es', 'en'):
            return v
    except OSError:
        pass
    return None


def save_lang(lang):
    try:
        with open(CONF, 'w', encoding='utf-8') as f:
            f.write(lang)
    except OSError:
        pass


STR = {
# ------------------------------------------------------------------ explorador
'title':            {'es': 'RUST - INSTRUMENTOS',        'en': 'RUST - INSTRUMENTS'},
'empty':            {'es': '(carpeta vacia)',            'en': '(empty folder)'},
'page_of':          {'es': '---- pagina %d de %d   (%d elementos) ----',
                     'en': '---- page %d of %d   (%d items) ----'},
'm_open':           {'es': '[numero] abrir',             'en': '[number] open'},
'm_back':           {'es': '[V] volver atras',           'en': '[V] go back'},
'm_next':           {'es': '[S] pag. siguiente',         'en': '[S] next page'},
'm_prev':           {'es': '[A] pag. anterior',          'en': '[A] prev page'},
'm_search':         {'es': '[F] buscar',                 'en': '[F] search'},
'm_simpall':        {'es': '[T] simplificar .mid de aqui',
                     'en': '[T] simplify .mid here'},
'm_backup':         {'es': '[B] backup al Escritorio',   'en': '[B] backup to Desktop'},
'm_github':         {'es': '[G] subir a GitHub',         'en': '[G] upload to GitHub'},
'm_lang':           {'es': '[I] idioma: Espanol',        'en': '[I] language: English'},
'm_quit':           {'es': '[Q] salir',                  'en': '[Q] quit'},
'option':           {'es': '  Opcion: ',                 'en': '  Option: '},
'bad_option':       {'es': 'Opcion no valida.',          'en': 'Invalid option.'},
'at_root':          {'es': 'Ya estas en la carpeta instruments.',
                     'en': 'You are already at the instruments folder.'},
'press_enter':      {'es': '\n  Pulsa Enter para continuar...',
                     'en': '\n  Press Enter to continue...'},

# ------------------------------------------------------------------ selector
'lang_title':       {'es': 'IDIOMA / LANGUAGE',          'en': 'LANGUAGE / IDIOMA'},
'lang_choose':      {'es': '  Elige idioma / choose language:',
                     'en': '  Choose language / elige idioma:'},
'lang_opt_es':      {'es': '   [1] Espanol',             'en': '   [1] Espanol'},
'lang_opt_en':      {'es': '   [2] English',             'en': '   [2] English'},
'lang_set':         {'es': 'Idioma cambiado a Espanol.', 'en': 'Language switched to English.'},

# ------------------------------------------------------------------ ficha
'f_title':          {'es': 'FICHERO',                    'en': 'FILE'},
'f_name':           {'es': '   Nombre  : %s',            'en': '   Name    : %s'},
'f_folder':         {'es': 'CARPETA',                    'en': 'FOLDER'},
'f_size':           {'es': 'TAMANO',                     'en': 'SIZE'},
'f_cmd':            {'es': 'Comando de Rust:',           'en': 'Rust command:'},
'f_sub1':           {'es': 'Esta en una subcarpeta. Si Rust no lo encuentra, prueba la',
                     'en': 'It is inside a subfolder. If Rust cannot find it, try'},
'f_sub2':           {'es': 'opcion 2 o mueve el fichero a la raiz de instruments.',
                     'en': 'option 2 or move the file to the instruments root.'},
'f_1':              {'es': 'Copiar comando al portapapeles',
                     'en': 'Copy command to clipboard'},
'f_2':              {'es': 'Copiar comando con la ruta de la subcarpeta',
                     'en': 'Copy command including the subfolder path'},
'f_3_mid':          {'es': 'Simplificar este MIDI',      'en': 'Simplify this MIDI'},
'f_3_rec':          {'es': 'Simplificar (no disponible para .rec)',
                     'en': 'Simplify (not available for .rec)'},
'f_3_other':        {'es': 'Simplificar (solo ficheros .mid)',
                     'en': 'Simplify (.mid files only)'},
'f_4':              {'es': 'Eliminar fichero',           'en': 'Delete file'},
'f_0':              {'es': 'Volver',                     'en': 'Back'},
'copied':           {'es': 'Copiado: %s',                'en': 'Copied: %s'},
'copy_fail':        {'es': 'No se pudo copiar al portapapeles.',
                     'en': 'Could not copy to the clipboard.'},

# ------------------------------------------------------------------ acciones
'only_mid':         {'es': 'Solo se pueden simplificar ficheros .mid',
                     'en': 'Only .mid files can be simplified'},
'no_script':        {'es': 'Falta simplificar_midi.py en la carpeta instruments.',
                     'en': 'simplificar_midi.py is missing from the instruments folder.'},
'no_sync':          {'es': 'Falta git_sync.py en la carpeta instruments.',
                     'en': 'git_sync.py is missing from the instruments folder.'},
'simp_title':       {'es': 'SIMPLIFICANDO',              'en': 'SIMPLIFYING'},
'simp_src':         {'es': 'ORIGEN',                     'en': 'SOURCE'},
'simp_dst':         {'es': 'DESTINO',                    'en': 'OUTPUT'},
'simp_all_title':   {'es': 'SIMPLIFICANDO CARPETA',      'en': 'SIMPLIFYING FOLDER'},
'simp_all_ask':     {'es': '  Simplificar los %d .mid de esta carpeta? (S/N): ',
                     'en': '  Simplify the %d .mid files in this folder? (Y/N): '},
'simp_all_none':    {'es': 'No hay ficheros .mid en esta carpeta.',
                     'en': 'There are no .mid files in this folder.'},
'simp_all_done':    {'es': 'Listo. Resultados en la carpeta Simplificados.',
                     'en': 'Done. Results are in the Simplificados folder.'},
'del_protected':    {'es': 'Ese fichero es parte de la herramienta; no se borra desde aqui.',
                     'en': 'That file is part of the toolkit; it cannot be deleted here.'},
'del_ask':          {'es': '  ELIMINAR "%s" de forma permanente? (S/N): ',
                     'en': '  Permanently DELETE "%s"? (Y/N): '},
'del_fail':         {'es': 'No se ha podido eliminar: %s',
                     'en': 'Could not delete: %s'},
'del_ok':           {'es': 'Eliminado: %s',              'en': 'Deleted: %s'},
'cancelled':        {'es': 'Cancelado.',                 'en': 'Cancelled.'},

# ------------------------------------------------------------------ backup
'bk_title':         {'es': 'BACKUP DE LA CARPETA INSTRUMENTS',
                     'en': 'BACKUP OF THE INSTRUMENTS FOLDER'},
'bk_src':           {'es': 'ORIGEN',                     'en': 'SOURCE'},
'bk_dst':           {'es': 'DESTINO',                    'en': 'TARGET'},
'bk_warn':          {'es': 'Son unos 2 GB y ~90.000 ficheros: puede tardar varios minutos.',
                     'en': 'About 2 GB and ~90,000 files: this can take several minutes.'},
'bk_ask':           {'es': '  Continuar? (S/N): ',       'en': '  Continue? (Y/N): '},
'bk_copying':       {'es': 'Copiando...',                'en': 'Copying...'},
'bk_cancel':        {'es': 'Backup cancelado.',          'en': 'Backup cancelled.'},
'bk_fail':          {'es': 'ERROR durante el backup.',   'en': 'ERROR during the backup.'},
'bk_ok':            {'es': 'Backup creado en el Escritorio: %s',
                     'en': 'Backup created on the Desktop: %s'},

# ------------------------------------------------------------------ busqueda
'se_ask':           {'es': '  Buscar (parte del nombre): ',
                     'en': '  Search (part of the name): '},
'se_working':       {'es': 'Buscando en todo el arbol...',
                     'en': 'Searching the whole tree...'},
'se_cancel':        {'es': 'Busqueda cancelada.',        'en': 'Search cancelled.'},
'se_none':          {'es': 'Sin resultados para "%s".',  'en': 'No results for "%s".'},
'se_title':         {'es': 'RESULTADOS DE "%s"   (%d%s)',
                     'en': 'RESULTS FOR "%s"   (%d%s)'},
'se_page':          {'es': '  ---- pagina %d de %d ----','en': '  ---- page %d of %d ----'},
'se_menu':          {'es': '  [numero] abrir   [S] siguiente   [A] anterior   [0] volver',
                     'en': '  [number] open   [S] next   [A] previous   [0] back'},

# ------------------------------------------------------------------ git sync
'g_title':          {'es': 'SUBIR LA CARPETA INSTRUMENTS A GITHUB',
                     'en': 'UPLOAD THE INSTRUMENTS FOLDER TO GITHUB'},
'g_repo':           {'es': '\n  Repositorio: %s',        'en': '\n  Repository: %s'},
'g_folder':         {'es': '  Carpeta    : %s\n',        'en': '  Folder     : %s\n'},
'g_nogit':          {'es': '  No se encuentra Git.\n  Instalalo desde https://git-scm.com/download/win y vuelve a probar.',
                     'en': '  Git was not found.\n  Install it from https://git-scm.com/download/win and try again.'},
'g_init':           {'es': '  Inicializando repositorio git...',
                     'en': '  Initialising git repository...'},
'g_remote':         {'es': '  Actualizando la URL de origin...',
                     'en': '  Updating the origin URL...'},
'g_checking':       {'es': '  Revisando cambios...',     'en': '  Checking for changes...'},
'g_adderr':         {'es': '  ERROR al preparar los ficheros.',
                     'en': '  ERROR while staging the files.'},
'g_nochanges':      {'es': '\n  No hay cambios que subir. Todo esta ya sincronizado.',
                     'en': '\n  Nothing to upload. Everything is already in sync.'},
'g_version':        {'es': '\n  Version   : %s',         'en': '\n  Version   : %s'},
'g_files':          {'es': '  Ficheros  : %d nuevos, %d modificados, %d borrados',
                     'en': '  Files     : %d added, %d modified, %d removed'},
'g_total':          {'es': '  Total     : %d ficheros reproducibles',
                     'en': '  Total     : %d playable files'},
'g_first':          {'es': '\n  Es la PRIMERA subida a este repositorio.',
                     'en': '\n  This is the FIRST upload to this repository.'},
'g_ask':            {'es': '\n  Subir ahora? (S/N): ',   'en': '\n  Upload now? (Y/N): '},
'g_cancel':         {'es': '\n  Cancelado. No se ha subido nada.',
                     'en': '\n  Cancelled. Nothing was uploaded.'},
'g_commit':         {'es': '\n  Creando commit...',      'en': '\n  Creating commit...'},
'g_pushing':        {'es': '  Subiendo a GitHub (no cierres la ventana)...',
                     'en': '  Pushing to GitHub (do not close this window)...'},
'g_pusherr':        {'es': '\n  ERROR al subir.\n  Si pide usuario/contrasena usa un Personal Access Token,\n  o instala GitHub CLI y ejecuta:  gh auth login',
                     'en': '\n  ERROR while pushing.\n  If it asks for a username/password use a Personal Access Token,\n  or install GitHub CLI and run:  gh auth login'},
'g_done':           {'es': '\n  Listo. Version %s publicada.\n  El workflow de GitHub creara el ZIP de la release automaticamente.',
                     'en': '\n  Done. Version %s published.\n  The GitHub workflow will build the release ZIP automatically.'},
# ------------------------------------------------------------------ UI neon
'app_title':        {'es': 'INSTRUMENTS TOOL',           'en': 'INSTRUMENTS TOOL'},
'tag_dir':          {'es': 'CARPETA',                    'en': 'FOLDER'},
'pos':              {'es': 'pos',                        'en': 'pos'},
'press_key':        {'es': 'Pulsa una tecla para continuar...',
                     'en': 'Press any key to continue...'},
'nav_main':         {'es': 'FLECHAS moverse   ENTER abrir   IZQUIERDA volver   ESC salir',
                     'en': 'ARROWS move   ENTER open   LEFT back   ESC quit'},
'nav_list':         {'es': 'FLECHAS moverse   ENTER abrir   ESC volver',
                     'en': 'ARROWS move   ENTER open   ESC back'},
'nav_file':         {'es': 'FLECHAS moverse   ENTER elegir   ESC volver',
                     'en': 'ARROWS move   ENTER select   ESC back'},
'nav_lang':         {'es': 'FLECHAS moverse   ENTER confirmar',
                     'en': 'ARROWS move   ENTER confirm'},
'k_search':         {'es': 'buscar',                     'en': 'search'},
'k_simp':           {'es': 'simplificar',                'en': 'simplify'},
'k_backup':         {'es': 'backup',                     'en': 'backup'},
'k_git':            {'es': 'github',                     'en': 'github'},
'k_lang':           {'es': 'idioma',                     'en': 'language'},
'f_type':           {'es': 'TIPO',                       'en': 'TYPE'},
'se_head':          {'es': 'BUSCADOR',                   'en': 'SEARCH'},
'se_found':         {'es': 'HITS',                       'en': 'HITS'},
}


class Lang(object):
    def __init__(self, lang=None):
        self.lang = lang or load_lang() or DEFAULT

    def __call__(self, key, *args):
        s = STR.get(key, {}).get(self.lang, key)
        return (s % args) if args else s

    def yes(self, answer):
        """Acepta S y Y en los dos idiomas."""
        return answer.strip().lower() in ('s', 'y', 'si', 'yes')

    def set(self, lang):
        self.lang = lang
        save_lang(lang)
