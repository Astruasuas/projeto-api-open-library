import database
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('--author', type=str)
parser.add_argument('--top', type=int)
args = parser.parse_args()

conn = database.get_connection()
cur = conn.cursor()

if args.author:
    cur.execute('''
        SELECT b.title
        FROM books b
        JOIN author_book ab ON b.book_key = ab.book_key
        JOIN authors a ON ab.author_key = a.author_key
        WHERE a.author_name = %s
    ''', (args.author,))
    
    results = cur.fetchall()
    
    for row in results:
        print(row[0])

if args.top:
    cur.execute('''
                SELECT a.author_name, COUNT(ab.book_key) AS total
                FROM authors a
                JOIN author_book ab 
                ON a.author_key = ab.author_key
                GROUP BY a.author_name
                ORDER BY total DESC
                LIMIT %s;
                ''', (args.top,))
    
    results = cur.fetchall()
    
    for row in results:
        print(row[0], row[1])

cur.close()
conn.close()
