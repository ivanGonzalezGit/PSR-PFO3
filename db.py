import sqlite3

try:
    conn = sqlite3.connect('tareasDB.db')
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tareas(
            id_tarea INTEGER PRIMARY KEY AUTOINCREMENT,
            tarea TEXT NOT NULL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
except sqlite3.Error as e:
    print(f"Error al conectar o crear la tabla en la DB: {e}")
