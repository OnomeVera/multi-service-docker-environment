CREATE TABLE IF NOT EXISTS app_messages (id BIGSERIAL PRIMARY KEY, message TEXT NOT NULL);
INSERT INTO app_messages(message) SELECT 'Hello from PostgreSQL! Your containerized stack is working.' WHERE NOT EXISTS (SELECT 1 FROM app_messages);
