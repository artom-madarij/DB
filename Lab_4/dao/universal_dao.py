import pymysql
from flask import current_app

class UniversalDAO:
    def __init__(self):
        pass
    
    def get_connection(self):

        return pymysql.connect(
            host=current_app.config['MYSQL_HOST'],
            user=current_app.config['MYSQL_USER'],
            password=current_app.config['MYSQL_PASSWORD'],
            database=current_app.config['MYSQL_DB'],
            cursorclass=pymysql.cursors.DictCursor
        )
    
    def get_primary_key(self, table_name):

        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                cursor.execute(f"""
                    SELECT COLUMN_NAME 
                    FROM INFORMATION_SCHEMA.COLUMNS 
                    WHERE TABLE_SCHEMA = DATABASE() 
                    AND TABLE_NAME = '{table_name}' 
                    AND COLUMN_KEY = 'PRI'
                """)
                result = cursor.fetchone()
            connection.close()
            return result['COLUMN_NAME'] if result else 'id'
        except Exception as e:
            print(f"Error getting primary key for {table_name}: {e}")
            return 'id'
    
    def get_foreign_keys(self, table_name):
        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                cursor.execute(f"""
                    SELECT 
                        COLUMN_NAME,
                        REFERENCED_TABLE_NAME,
                        REFERENCED_COLUMN_NAME
                    FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
                    WHERE TABLE_SCHEMA = DATABASE() 
                    AND TABLE_NAME = '{table_name}'
                    AND REFERENCED_TABLE_NAME IS NOT NULL
                """)
                results = cursor.fetchall()
            connection.close()
            return results
        except Exception as e:
            print(f"Error getting foreign keys for {table_name}: {e}")
            return []
    
    def get_all(self, table_name):

        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT * FROM {table_name}")
                results = cursor.fetchall()
            connection.close()
            return results
        except Exception as e:
            print(f"Error in get_all: {e}")
            return []
    
    def get_by_id(self, table_name, record_id):

        try:
            primary_key = self.get_primary_key(table_name)
            connection = self.get_connection()
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT * FROM {table_name} WHERE {primary_key} = %s", (record_id,))
                result = cursor.fetchone()
            connection.close()
            return result
        except Exception as e:
            print(f"Error in get_by_id: {e}")
            return None
    
    def create(self, table_name, data):

        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                primary_key = self.get_primary_key(table_name)
                create_data = {k: v for k, v in data.items() if k != primary_key}
                
                columns = ', '.join(create_data.keys())
                placeholders = ', '.join(['%s'] * len(create_data))
                
                query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
                cursor.execute(query, tuple(create_data.values()))
                connection.commit()
                
                new_id = cursor.lastrowid
            connection.close()
            return new_id
        except Exception as e:
            print(f"Error in create: {e}")
            return None
    
    def update(self, table_name, record_id, data):

        try:
            primary_key = self.get_primary_key(table_name)
            connection = self.get_connection()
            with connection.cursor() as cursor:
                update_data = {k: v for k, v in data.items() if k != primary_key}
                
                if not update_data:
                    print("No valid fields to update")
                    return False
                    
                set_clause = ', '.join([f"{key} = %s" for key in update_data.keys()])
                
                query = f"UPDATE {table_name} SET {set_clause} WHERE {primary_key} = %s"
                values = tuple(update_data.values()) + (record_id,)
                
                print(f"Executing: {query} with values {values}")
                
                cursor.execute(query, values)
                connection.commit()
                
                affected_rows = cursor.rowcount
                print(f"Updated {affected_rows} row(s)")
            
            connection.close()
            return affected_rows > 0
        except Exception as e:
            print(f"Error in update: {e}")
            return False
    
    def delete(self, table_name, record_id):

        try:
            primary_key = self.get_primary_key(table_name)
            connection = self.get_connection()
            with connection.cursor() as cursor:
                cursor.execute(f"DELETE FROM {table_name} WHERE {primary_key} = %s", (record_id,))
                connection.commit()
                
                affected_rows = cursor.rowcount
            connection.close()
            return affected_rows > 0
        except Exception as e:
            print(f"Error in delete: {e}")
            return False
    
    def get_related_one_to_many(self, main_table, foreign_table, main_id):

        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                foreign_keys = self.get_foreign_keys(foreign_table)
                foreign_key = None
                
                for fk in foreign_keys:
                    if fk['REFERENCED_TABLE_NAME'].lower() == main_table.lower():
                        foreign_key = fk['COLUMN_NAME']
                        break
                
                if not foreign_key:
                    main_primary = self.get_primary_key(main_table)
                    foreign_key = f"{main_table[:-1]}_{main_primary}" if main_table.endswith('s') else f"{main_table}_{main_primary}"
                
                print(f"1:M: {main_table}.{main_id} -> {foreign_table}.{foreign_key}")
                
                query = f"SELECT * FROM {foreign_table} WHERE {foreign_key} = %s"
                cursor.execute(query, (main_id,))
                results = cursor.fetchall()
                
            connection.close()
            return results
        except Exception as e:
            print(f"Error in get_related_one_to_many: {e}")
            return []
    
    def get_related_many_to_many(self, main_table, related_table, junction_table, main_id):

        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                junction_foreign_keys = self.get_foreign_keys(junction_table)
                
                main_key = None
                related_key = None
                
                for fk in junction_foreign_keys:
                    if fk['REFERENCED_TABLE_NAME'].lower() == main_table.lower():
                        main_key = fk['COLUMN_NAME']
                    elif fk['REFERENCED_TABLE_NAME'].lower() == related_table.lower():
                        related_key = fk['COLUMN_NAME']
                
                if not main_key:
                    main_primary = self.get_primary_key(main_table)
                    main_key = f"{main_table[:-1]}_{main_primary}" if main_table.endswith('s') else f"{main_table}_{main_primary}"
                
                if not related_key:
                    related_primary = self.get_primary_key(related_table)
                    related_key = f"{related_table[:-1]}_{related_primary}" if related_table.endswith('s') else f"{related_table}_{related_primary}"
                
                print(f"M:M: {main_table}.{main_id} -> {junction_table} -> {related_table}")
                print(f"Keys: {main_key}, {related_key}")
                
                query = f"""
                    SELECT rt.* FROM {related_table} rt
                    JOIN {junction_table} jt ON rt.{self.get_primary_key(related_table)} = jt.{related_key}
                    WHERE jt.{main_key} = %s
                """
                cursor.execute(query, (main_id,))
                results = cursor.fetchall()
                
            connection.close()
            return results
        except Exception as e:
            print(f"Error in get_related_many_to_many: {e}")
            return []
    
    def get_all_one_to_many(self, main_table, foreign_table):

        try:
            connection = self.get_connection()
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT * FROM {main_table}")
                main_records = cursor.fetchall()
                
                result = []
                main_primary_key = self.get_primary_key(main_table)
                
                for main_record in main_records:
                    main_id = main_record[main_primary_key]
                    related_records = self.get_related_one_to_many(main_table, foreign_table, main_id)
                    
                    result.append({
                        'main_record': main_record,
                        'related_records': related_records,
                        'count': len(related_records)
                    })
                
            connection.close()
            return result
        except Exception as e:
            print(f"Error in get_all_one_to_many: {e}")
            return []