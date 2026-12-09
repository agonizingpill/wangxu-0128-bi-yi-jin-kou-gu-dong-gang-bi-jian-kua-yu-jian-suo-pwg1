CREATE TABLE translations_revisions (
    ref TEXT NOT NULL CHECK(length(ref) BETWEEN 1 AND 80),
    revision INTEGER NOT NULL CHECK(revision > 0),
    withdrawn INTEGER NOT NULL DEFAULT 0 CHECK(withdrawn IN (0,1)),
    source TEXT NOT NULL CHECK(length(source) BETWEEN 1 AND 80),
    prior INTEGER,
    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    nib_key TEXT NOT NULL CHECK(length(nib_key) BETWEEN 1 AND 400),
language TEXT NOT NULL CHECK(length(language) BETWEEN 1 AND 400),
term TEXT NOT NULL CHECK(length(term) BETWEEN 1 AND 400),
approved INTEGER NOT NULL CHECK (approved IN (0,1)),
rank INTEGER NOT NULL,
score INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
nibs_ref TEXT NOT NULL,
nibs_revision INTEGER NOT NULL,
    PRIMARY KEY (ref, revision),
    CHECK (prior IS NULL OR prior = revision - 1),
    FOREIGN KEY (ref, prior) REFERENCES translations_revisions (ref, revision),
FOREIGN KEY (nibs_ref,nibs_revision) REFERENCES nibs_revisions (ref, revision)
);
CREATE INDEX translations_unwithdrawn_reference ON translations_revisions (ref, revision DESC)
    WHERE withdrawn=0;
CREATE INDEX translations_by_timestamp ON translations_revisions (recorded_at, ref, revision);
CREATE VIEW translations_current AS
    SELECT r.* FROM translations_revisions AS r
    WHERE r.revision = (
        SELECT MAX(v.revision) FROM translations_revisions AS v WHERE v.ref=r.ref
    );
