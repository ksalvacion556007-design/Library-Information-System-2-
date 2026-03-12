#admin_transaction_logger.py

from utils.app_signals import app_signals
from datetime import datetime
import traceback
import time
from models.transaction_log_model import insert_transaction as model_insert_transaction


def _build_tx_dict(action_type, module, user_id, target_label, remarks, status_label):
    """Build a minimal transaction dict matching the reports view row keys."""
    act = (action_type or '').strip().upper()
    mod = (module or '').strip()
    verb_map = {
        'CREATE': 'Created',
        'UPDATE': 'Updated',
        'ARCHIVE': 'Archived',
        'DELETE': 'Deleted',
        'RESTORE': 'Restored',
        'LOGIN': 'Login',
        'LOGOUT': 'Logout'
    }
    verb = verb_map.get(act, act.title() if act else '')
    mlow = (mod or '').strip().lower()
    if act == 'CREATE' and mlow in ('admin', 'librarian', 'student', 'faculty'):
        action_performed = f"{verb} {mod.title()} Account"
    elif act in ('UPDATE', 'ARCHIVE', 'DELETE', 'RESTORE'):
        action_performed = f"{verb} User Account"
    else:
        if mlow in ('users', 'user', 'accounts'):
            action_performed = f"{verb} User Account"
        else:
            action_performed = f"{verb} {mod.title()}" if mod else verb

    performed_by = 'Self-Registration' if user_id is None else str(user_id)
    dt_str = datetime.now().strftime('%B %d, %Y - %I:%M %p')
    return {
        'datetime': dt_str,
        'action_performed': action_performed,
        'performed_by': performed_by,
        'affected_account': target_label or '',
        'validation': remarks or '',
        'status_raw': status_label,
        'status_label': 'Success' if str(status_label).strip().lower() in ('success', 'ok', 'completed', 'true', '1') else 'Failed'
    }


def log_transaction(action_type, module, user_id, target_label, remarks, status='Success', conn=None):
    try:
        attempts = 0
        max_attempts = 3
        success = False
        while attempts < max_attempts and not success:
            attempts += 1
            try:
                success = bool(model_insert_transaction(action_type, module, user_id, target_label, remarks, status=status))
                if success:
                    try:
                        tx = _build_tx_dict(action_type, module, user_id, target_label, remarks, status)
                        try:
                            app_signals.transaction_logged.emit(tx)
                        except Exception:
                            pass
                        try:
                            app_signals.user_list_changed.emit()
                        except Exception:
                            pass
                    except Exception:
                        pass
                    return True
            except Exception:
                try:
                    with open('error_log.txt', 'a', encoding='utf-8') as _f:
                        _f.write(f"\nAttempt {attempts} failed for insert_transaction: action={action_type} target={target_label}\n")
                        _f.write(traceback.format_exc())
                except Exception:
                    pass
            time.sleep(0.25)

        try:
            with open('error_log.txt', 'a', encoding='utf-8') as _f:
                _f.write(f"\nFailed to write transaction log after {max_attempts} attempts: action={action_type} target={target_label}\n")
        except Exception:
            pass
    except Exception:
        try:
            with open('error_log.txt', 'a', encoding='utf-8') as _f:
                _f.write(f"\nUnhandled exception in log_transaction for action={action_type} target={target_label}\n")
                _f.write(traceback.format_exc())
        except Exception:
            pass

    try:
        tx = _build_tx_dict(action_type, module, user_id, target_label, remarks, status or 'Failed')
        try:
            app_signals.transaction_logged.emit(tx)
        except Exception:
            pass
    except Exception:
        pass
    return False
