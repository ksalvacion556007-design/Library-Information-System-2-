import importlib
try:
    importlib.import_module('controllers.login_controller')
    print('IMPORT_OK controllers.login_controller')
except Exception as e:
    print('IMPORT_ERROR controllers.login_controller', repr(e))
    raise
