USE steam_;

DROP TABLE IF EXISTS UserDeletionLog;
DROP TABLE IF EXISTS UserReview;

DROP PROCEDURE IF EXISTS sp_insert_user_review;
DROP PROCEDURE IF EXISTS sp_link_user_game_by_names;
DROP PROCEDURE IF EXISTS sp_insert_nonames;
DROP PROCEDURE IF EXISTS sp_get_game_price_stats;
DROP PROCEDURE IF EXISTS sp_create_random_tables;
DROP FUNCTION IF EXISTS fn_calculate_game_statistics;

DROP TRIGGER IF EXISTS trg_check_user_game_exists;
DROP TRIGGER IF EXISTS trg_prevent_user_deletion;
DROP TRIGGER IF EXISTS trg_min_game_status;
DROP TRIGGER IF EXISTS trg_log_user_deletion;

CREATE TABLE UserReview (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    game_id INT NOT NULL,
    rating INT CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE UserDeletionLog (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    Achievement_id INT,
    game_id int,
    deleted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

DELIMITER $$
CREATE TRIGGER trg_check_user_game_exists
BEFORE INSERT ON UserReview
FOR EACH ROW
BEGIN
    DECLARE user_exists INT;
    DECLARE game_exists INT;
    
    SELECT COUNT(*) INTO user_exists FROM UserAccount WHERE user_id = NEW.user_id;
    SELECT COUNT(*) INTO game_exists FROM Game WHERE game_id = NEW.game_id;
    
    IF user_exists = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'User does not exist';
    END IF;
    
    IF game_exists = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Game does not exist';
    END IF;
END$$
DELIMITER ;

DELIMITER $$
CREATE PROCEDURE sp_insert_user_review(
    IN p_user_id INT,
    IN p_game_id INT,
    IN p_rating INT,
    IN p_comment TEXT
)
BEGIN
    INSERT INTO UserReview (user_id, game_id, rating, comment)
    VALUES (p_user_id, p_game_id, p_rating, p_comment);
END$$
DELIMITER ;

DELIMITER $$
CREATE PROCEDURE sp_link_user_game_by_names(
    IN p_user_name VARCHAR(100),
    IN p_game_title VARCHAR(150)
)
BEGIN
    DECLARE v_user_id INT;
    DECLARE v_game_id INT;
    
    SELECT user_id INTO v_user_id FROM UserAccount WHERE user_name = p_user_name;
    SELECT game_id INTO v_game_id FROM Game WHERE title = p_game_title;
    
    IF v_user_id IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'User not found';
    END IF;
    
    IF v_game_id IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Game not found';
    END IF;
    
    INSERT INTO UserGame (user_id, game_id, purchase_date, status, hours_played)
    VALUES (v_user_id, v_game_id, NOW(), 'installed', 0);
END$$
DELIMITER ;

DELIMITER $$
CREATE PROCEDURE sp_insert_nonames()
BEGIN
    DECLARE i INT DEFAULT 1;
    
    WHILE i <= 10 DO
        INSERT INTO UserAccount (user_name, email, password_hash, country)
        VALUES (CONCAT('Noname', i), CONCAT('noname', i, '@example.com'), 'hash', 'Unknown');
        SET i = i + 1;
    END WHILE;
END$$
DELIMITER ;

DELIMITER $$
CREATE FUNCTION fn_calculate_game_statistics(
    p_stat_type VARCHAR(10)
) RETURNS DECIMAL(10,2)
READS SQL DATA
DETERMINISTIC
BEGIN
    DECLARE result DECIMAL(10,2);
    
    IF p_stat_type = 'MAX' THEN
        SELECT MAX(price) INTO result FROM Game WHERE price IS NOT NULL;
    ELSEIF p_stat_type = 'MIN' THEN
        SELECT MIN(price) INTO result FROM Game WHERE price IS NOT NULL;
    ELSEIF p_stat_type = 'AVG' THEN
        SELECT AVG(price) INTO result FROM Game WHERE price IS NOT NULL;
    ELSEIF p_stat_type = 'SUM' THEN
        SELECT SUM(price) INTO result FROM Game WHERE price IS NOT NULL;
    ELSE
        SET result = 0;
    END IF;
    
    RETURN result;
END$$
DELIMITER ;

DELIMITER $$
CREATE PROCEDURE sp_get_game_price_stats()
BEGIN
    SELECT 
        fn_calculate_game_statistics('MAX') as max_price,
        fn_calculate_game_statistics('MIN') as min_price,
        fn_calculate_game_statistics('AVG') as avg_price,
        fn_calculate_game_statistics('SUM') as sum_price;
END$$
DELIMITER ;

DELIMITER $$
CREATE PROCEDURE sp_create_random_tables()
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE v_game_id INT;
    DECLARE v_title VARCHAR(150);
    DECLARE table1_name VARCHAR(100);
    DECLARE table2_name VARCHAR(100);
    DECLARE cur CURSOR FOR SELECT game_id, title FROM Game;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
    
    SET table1_name = CONCAT('backup_table1_', DATE_FORMAT(NOW(), '%Y%m%d_%H%i%s'));
    SET table2_name = CONCAT('backup_table2_', DATE_FORMAT(NOW(), '%Y%m%d_%H%i%s'));
    
    SET @drop1 = CONCAT('DROP TABLE IF EXISTS ', table1_name);
    PREPARE stmt_drop1 FROM @drop1;
    EXECUTE stmt_drop1;
    DEALLOCATE PREPARE stmt_drop1;
    
    SET @drop2 = CONCAT('DROP TABLE IF EXISTS ', table2_name);
    PREPARE stmt_drop2 FROM @drop2;
    EXECUTE stmt_drop2;
    DEALLOCATE PREPARE stmt_drop2;
    
    SET @create1 = CONCAT('CREATE TABLE ', table1_name, ' LIKE Game');
    PREPARE stmt1 FROM @create1;
    EXECUTE stmt1;
    DEALLOCATE PREPARE stmt1;
    
    SET @create2 = CONCAT('CREATE TABLE ', table2_name, ' LIKE Game');
    PREPARE stmt2 FROM @create2;
    EXECUTE stmt2;
    DEALLOCATE PREPARE stmt2;
    
    OPEN cur;
    read_loop: LOOP
        FETCH cur INTO v_game_id, v_title;
        IF done THEN
            LEAVE read_loop;
        END IF;
        
        IF RAND() < 0.5 THEN
            SET @insert1 = CONCAT('INSERT INTO ', table1_name, ' SELECT * FROM Game WHERE game_id = ', v_game_id);
            PREPARE stmt3 FROM @insert1;
            EXECUTE stmt3;
            DEALLOCATE PREPARE stmt3;
        ELSE
            SET @insert2 = CONCAT('INSERT INTO ', table2_name, ' SELECT * FROM Game WHERE game_id = ', v_game_id);
            PREPARE stmt4 FROM @insert2;
            EXECUTE stmt4;
            DEALLOCATE PREPARE stmt4;
        END IF;
    END LOOP;
    CLOSE cur;
    
    SELECT table1_name, table2_name;
END$$
DELIMITER ;

DELIMITER $$
CREATE TRIGGER trg_prevent_user_deletion
BEFORE DELETE ON UserAccount
FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'User deletion is not allowed';
END$$
DELIMITER ;

DELIMITER $$
CREATE TRIGGER trg_min_game_status
BEFORE DELETE ON GameStatus
FOR EACH ROW
BEGIN
    DECLARE status_count INT;
    SELECT COUNT(*) INTO status_count FROM GameStatus;
    
    IF status_count <= 6 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Cannot delete - minimum 6 status required';
    END IF;
END$$
DELIMITER ;

DELIMITER $$
CREATE TRIGGER trg_log_user_deletion
AFTER DELETE ON Achievement
FOR EACH ROW
BEGIN
    INSERT INTO UserDeletionLog (Achievement_id, game_id)
    VALUES (OLD.Achievement_id, OLD.game_id);
END$$
DELIMITER ;