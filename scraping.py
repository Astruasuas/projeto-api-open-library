import requests
import json
import os
from dotenv import load_dotenv
import database

load_dotenv()

url = 'https://openlibrary.org/search.json?q=science+fiction'

user_agent = os.getenv('USER_AGENT')
headers = {
    "User-Agent" : user_agent # ProgramName (youremail@email.com)
}

response = requests.get(url)

conn = database.get_connection()
cur = conn.cursor()

for book in response.json()['docs']:
    
    author_key_list     = book.get('author_key')            or []
    author_name_list    = book.get('author_name')           or []
    ebook_access        = book.get('ebook_access')          or None
    edition_count       = book.get('edition_count')         or None
    first_publish_year  = book.get('first_publish_year')    or None
    isbn_list           = book.get('ia')                    or []
    book_key            = book.get('key')                   or None
    language_list       = book.get('language')              or []
    title               = book.get('title')                 or None

    # If book already exists, skips it.

    cur.execute('''
                SELECT book_key
                FROM books
                WHERE book_key = %s
                ''', (book_key,))
    exists = cur.fetchone()

    if exists is None:

        # Verifications

        # If key already exists, creating if it doesn't.
        author_pair = zip(author_key_list, author_name_list)
        for pair in author_pair:

            author_key = pair[0]
            author_name = pair[1]

            cur.execute('''
                        SELECT *
                        FROM authors
                        WHERE author_key = %s
                        ''', (author_key,))
            auth = cur.fetchone()

            if auth is None:
                cur.execute('''
                            INSERT INTO authors(author_key, author_name)
                            VALUES (%s, %s)
                            ''', (author_key, author_name,))
                conn.commit()
                
        # Verifying language
        for language in language_list:
            cur.execute('''
                        SELECT lang
                        FROM languages
                        WHERE lang = %s
                        ''', (language,))
            auth = cur.fetchone()

            if auth is None:
                cur.execute('''
                            INSERT INTO languages(lang)
                            VALUES (%s)
                            ''', (language,))
                
        # Inserting values

        # The values were already verified Authors and Languages.
        # That leaves inserting into: author_book, book_language and books.
        # And verifying/inserting into ISBN. This has to come last because of FK with books.

        
        # books
        cur.execute('''
                    INSERT INTO books(
                    book_key,
                    title,
                    ebook_access,
                    edition_count,
                    first_publish_year)
                    VALUES (%s, %s, %s, %s, %s)
                    ''',(
                        book_key,
                        title,
                        ebook_access,
                        edition_count,
                        first_publish_year,
                    ))
        
        conn.commit()
        
        # author_book
        for author_key in author_key_list:

            cur.execute('''
                        INSERT INTO author_book(author_key, book_key)
                        VALUES (%s, %s)
                        ''', (author_key, book_key,))
            
            conn.commit()
            
        # book_language
        for language in language_list:

            cur.execute('''
                        INSERT INTO book_language(book_key, lang)
                        VALUES (%s, %s)
                        ''', (book_key, language,))
            
            conn.commit()

        # Verifying ISBN
        for code in isbn_list:

            cur.execute('''
                        SELECT isbn_code
                        FROM isbn
                        WHERE isbn_code = %s
                        ''', (code,))
            auth = cur.fetchone()

            if auth is None:
                cur.execute('''
                            INSERT INTO isbn(isbn_code, book_key)
                            VALUES (%s, %s)
                            ''', (code, book_key))
                conn.commit()

        print('Finalizado!')

cur.close()
conn.close()