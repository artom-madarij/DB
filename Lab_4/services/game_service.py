from dao.game_dao import GameDAO

class GameService:
    def __init__(self):
        self.dao = GameDAO()

    def get_all_games(self):
        return self.dao.get_all_games()

    def get_game(self, game_id):
        return self.dao.get_game_by_id(game_id)

    def add_game(self, game_data):
        return self.dao.add_game(game_data)

    def get_users_by_game(self, game_id):
        return self.dao.get_users_by_game(game_id)

    def get_game_achievements(self, game_id):
        return self.dao.get_game_achievements(game_id)