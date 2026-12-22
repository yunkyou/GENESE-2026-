-- Run as admin AFTER seed.py. The web app connects as genese_app.
CREATE USER 'genese_app'@'%' IDENTIFIED BY 'change-me';
GRANT SELECT, UPDATE (has_voted) ON genese.voters TO 'genese_app'@'%';
GRANT SELECT, INSERT ON genese.ballots TO 'genese_app'@'%';
GRANT SELECT, UPDATE ON genese.chain_head TO 'genese_app'@'%';
GRANT SELECT, INSERT ON genese.audit_logs TO 'genese_app'@'%';
GRANT SELECT ON genese.analysts TO 'genese_app'@'%';
