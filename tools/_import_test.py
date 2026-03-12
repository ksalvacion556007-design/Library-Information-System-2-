import importlib, sys
mods=['views.librarian_dashboard_view','controllers.librarian_dashboard_controller']
for m in mods:
    try:
        importlib.import_module(m)
        print('IMPORT_OK', m)
    except Exception as e:
        print('IMPORT_ERROR', m, repr(e))
        sys.exit(1)
print('ALL_IMPORTS_OK')
