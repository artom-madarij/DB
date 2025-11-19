from dao.user_dao import UserDAO

class UserService:
    def __init__(self):
        self.dao = UserDAO()

    def get_all_users(self):
        return self.dao.get_all_users()

    def get_user(self, user_id):
        return self.dao.get_user_by_id(user_id)

    def add_user(self, user):
        return self.dao.add_user(user)

    def update_user(self, user_id, data):
        return self.dao.update_user(user_id, data)

    def delete_user(self, user_id):
        return self.dao.delete_user(user_id)
