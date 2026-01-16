#!/usr/bin/env python3
"""
Script simples para consultar mensagens no banco SQLite
"""
import sqlite3
import sys
from datetime import datetime

def query_messages(db_path="dummy.db"):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Query all messages
        cursor.execute("SELECT id, content, created_at FROM messages ORDER BY created_at DESC")
        messages = cursor.fetchall()
        
        print(f"\n=== Mensagens no banco de dados ({db_path}) ===\n")
        
        if not messages:
            print("Nenhuma mensagem encontrada.")
        else:
            for i, (msg_id, content, created_at) in enumerate(messages, 1):
                print(f"Mensagem {i}:")
                print(f"  ID:        {msg_id}")
                print(f"  Content:   {content}")
                print(f"  CreatedAt: {created_at}")
                print()
        
        print(f"Total: {len(messages)} mensagem(ns)\n")
        
        conn.close()
        
    except sqlite3.Error as e:
        print(f"Erro ao consultar banco de dados: {e}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print(f"Banco de dados não encontrado: {db_path}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    db_path = sys.argv[1] if len(sys.argv) > 1 else "dummy.db"
    query_messages(db_path)
