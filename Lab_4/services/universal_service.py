from dao.universal_dao import UniversalDAO

class UniversalService:
    def __init__(self):
        self.universal_dao = UniversalDAO()
    
    def get_all(self, table_name):
        return self.universal_dao.get_all(table_name)
    
    def get_by_id(self, table_name, record_id):
        return self.universal_dao.get_by_id(table_name, record_id)
    
    def create(self, table_name, data):
        return self.universal_dao.create(table_name, data)
    
    def update(self, table_name, record_id, data):
        return self.universal_dao.update(table_name, record_id, data)
    
    def delete(self, table_name, record_id):
        return self.universal_dao.delete(table_name, record_id)
    
    def get_one_to_many_relationship(self, main_table, foreign_table, main_id):
        return self.universal_dao.get_related_one_to_many(main_table, foreign_table, main_id)
    
    def get_many_to_many_relationship(self, main_table, related_table, junction_table, main_id):
        return self.universal_dao.get_related_many_to_many(main_table, related_table, junction_table, main_id)
    
    def get_all_one_to_many_relationships(self, main_table, foreign_table):
        return self.universal_dao.get_all_one_to_many(main_table, foreign_table)