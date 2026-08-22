import sys
import socket
from pathlib import Path

def run_diagnostics():
    print("========================================")
    print("MEMBER 2 SERVER DIAGNOSTIC")
    print("========================================")
    print("")

    # 1. Check Python Version
    py_version = sys.version.split()[0]
    py_pass = sys.version_info >= (3, 11)
    print(f"Python version:      {py_version} ({'PASS' if py_pass else 'FAIL - Python 3.11+ required'})")

    # 2. Check FastAPI installation
    try:
        import fastapi
        fastapi_pass = True
        print("FastAPI:             PASS")
    except ImportError:
        fastapi_pass = False
        print("FastAPI:             FAIL (Not installed)")

    # 3. Check Uvicorn installation
    try:
        import uvicorn
        uvicorn_pass = True
        print("Uvicorn:             PASS")
    except ImportError:
        uvicorn_pass = False
        print("Uvicorn:             FAIL (Not installed)")

    # 4. Check Application Import
    import_pass = False
    import_error = ""
    if fastapi_pass:
        try:
            from knowledge_service.main import app
            import_pass = True
            print("Application import:  PASS")
        except Exception as e:
            import_error = str(e)
            print(f"Application import:  FAIL ({import_error})")
    else:
        print("Application import:  SKIP")

    # 5. Check Database Initialization
    db_pass = False
    db_error = ""
    try:
        from sqlalchemy import text
        from knowledge_service.database import init_db, SessionLocal
        init_db()
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        db_pass = True
        print("Database:            PASS")
    except Exception as e:
        db_error = str(e)
        print(f"Database:            FAIL ({db_error})")

    # 6. Check Port Availability
    from knowledge_service.config import PORT, HOST
    port_to_check = PORT
    host_to_check = HOST
    
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        # Attempt to bind to host & port
        s.bind((host_to_check, port_to_check))
        port_available = True
        print(f"Port {port_to_check} ({host_to_check}): AVAILABLE")
    except OSError:
        port_available = False
        print(f"Port {port_to_check} ({host_to_check}): UNAVAILABLE (Already in use or restricted)")
    finally:
        s.close()

    print("")
    print("========================================")
    
    all_passed = py_pass and fastapi_pass and uvicorn_pass and import_pass and db_pass and port_available
    if all_passed:
        print("READY TO START SERVER")
    else:
        print("DIAGNOSTIC FAILED - PLEASE FIX THE ERRORS ABOVE")
    print("========================================")

if __name__ == "__main__":
    run_diagnostics()
