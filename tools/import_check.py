import importlib, sys
mods = [
    'models.classification_model',
    'models.librarian_classification_model',
    'models.book_model',
    'models.librarian_book_model',
    'controllers.librarian_BookManagementPopUps_controller',
    'controllers.librarian_BookManagement_controller',
    'views.librarian_BookClassification_view'
]
for m in mods:
    try:
        importlib.import_module(m)
        print('IMPORT_OK', m)
    except Exception as e:
        print('IMPORT_ERROR', m, repr(e))
        sys.exit(1)
print('ALL_IMPORTS_OK')
