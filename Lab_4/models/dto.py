class UserDTO:
    def __init__(self, user_id, user_name, email, signup_date, status, country):
        self.user_id = user_id
        self.user_name = user_name
        self.email = email
        self.signup_date = signup_date
        self.status = status
        self.country = country

    def to_dict(self):
        return {
            'user_id': self.user_id,
            'user_name': self.user_name,
            'email': self.email,
            'signup_date': str(self.signup_date),
            'status': self.status,
            'country': self.country
        }

class GameDTO:
    def __init__(self, game_id, title, description, release_date, price, genre, publisher_name):
        self.game_id = game_id
        self.title = title
        self.description = description
        self.release_date = release_date
        self.price = float(price) if price else 0.0
        self.genre = genre
        self.publisher_name = publisher_name

    def to_dict(self):
        return {
            'game_id': self.game_id,
            'title': self.title,
            'description': self.description,
            'release_date': str(self.release_date) if self.release_date else None,
            'price': self.price,
            'genre': self.genre,
            'publisher_name': self.publisher_name
        }