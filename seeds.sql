
INSERT OR IGNORE INTO users (id, username, name, role, bio, cover) VALUES
  (1,'you','Estudiante','Estudiante','', ''),
  (2,'dani','Dani Garcia','Estudiante','Estudiante de informática', '');

INSERT OR IGNORE INTO achievements (id, code, title, description, icon) VALUES
  (1,'first','Primer paso','Registró su primera actividad','goal1.png'),
  (2,'warming','Calentando','Registró cinco actividades','goal2.png'),
  (3,'climber','Escalador','Alcanzó nivel 5','goal3.png');

INSERT OR IGNORE INTO user_achievements (user_id, ach_id) VALUES (2,1);
