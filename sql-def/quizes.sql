CREATE TABLE Quizes (
    QuizId         INT IDENTITY PRIMARY KEY,
    Title          TEXT NOT NULL,
    Description    TEXT NOT NULL,
    OwnerId        INT,
    TimeCreated    INT,
    TimeUpdated    INT,
    Visibility     INT,
    Views          INT,
    PracticePlays  INT,
    QuizData       TEXT,

	CONSTRAINT owner_id_link
	FOREIGN KEY (OwnerId)
	REFERENCES Users(UserId)
);
