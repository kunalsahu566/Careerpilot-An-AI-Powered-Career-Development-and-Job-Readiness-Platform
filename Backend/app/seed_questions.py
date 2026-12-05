cat > app/seed_questions.py << 'EOF'
"""
Run once to populate the questions collection with the assessment question bank.

Usage (from Backend/, venv active):
    python3 -m app.seed_questions

Safe to re-run: it upserts by question_id, so you can edit questions here and
re-seed to update them.

Every skill has 8 questions across 4 topics (2 per topic). The topics are what
power the "strengths" and "needs work" breakdown after an attempt.
Skill names match the names used in career_roles (e.g. "Machine Learning") so
assessment results line up with the skills a target role asks for.
"""

import asyncio
from app.database import db


def q(question_id, skill, topic, difficulty, question, options, correct_index, explanation):
    return {
        "question_id": question_id,
        "skill": skill,
        "topic": topic,
        "difficulty": difficulty,
        "question": question,
        "options": options,
        "correct_index": correct_index,
        "explanation": explanation,
    }


QUESTIONS = [
    # ------------------------------------------------------------------ Python
    q("py-01", "Python", "Data structures", "Easy",
      "Which of these Python data types is immutable?",
      ["list", "dict", "set", "tuple"], 3,
      "A tuple cannot be changed after it is created. Lists, dicts and sets are all mutable."),
    q("py-02", "Python", "Data structures", "Easy",
      "What does `len({1, 2, 2, 3})` return?",
      ["4", "3", "2", "It raises an error"], 1,
      "A set stores each distinct value once, so {1, 2, 2, 3} is just {1, 2, 3}, which has 3 elements."),
    q("py-03", "Python", "Functions", "Medium",
      "What do these calls print? `def f(x, items=[]): items.append(x); return items` then `print(f(1))` and `print(f(2))`",
      ["[1] then [2]", "It raises an error", "[1] then [1, 2]", "[1, 2] then [1, 2]"], 2,
      "The default list is created once, when the function is defined, and shared by every call that doesn't pass its own list. The second call appends to the same list."),
    q("py-04", "Python", "Functions", "Easy",
      "What does `*args` let a function accept?",
      ["Only keyword arguments", "Exactly one list argument", "Arguments of type str only", "Any number of positional arguments"], 3,
      "`*args` collects any extra positional arguments into a tuple."),
    q("py-05", "Python", "Syntax & comprehensions", "Easy",
      "What does `[x * 2 for x in range(3)]` evaluate to?",
      ["[0, 2, 4]", "[2, 4, 6]", "[0, 1, 2]", "[0, 2, 4, 6]"], 0,
      "`range(3)` produces 0, 1, 2, and each value is doubled: [0, 2, 4]."),
    q("py-06", "Python", "Syntax & comprehensions", "Easy",
      "What is `'python'[1:4]`?",
      ["'pyt'", "'ytho'", "'yth'", "'pyth'"], 2,
      "Slices start at the first index and stop before the second. Indexes 1, 2 and 3 are 'y', 't' and 'h'."),
    q("py-07", "Python", "OOP & errors", "Easy",
      "What is the purpose of `__init__` in a Python class?",
      ["It deletes an object", "It initialises a new instance when it is created", "It defines a class-level constant", "It imports the class's dependencies"], 1,
      "`__init__` runs when a new instance is created and is where you set up its initial state."),
    q("py-08", "Python", "OOP & errors", "Medium",
      "Which block runs whether or not an exception was raised in the `try` block?",
      ["except", "else", "raise", "finally"], 3,
      "`finally` always runs, which makes it the right place for cleanup such as closing files. `else` runs only when no exception occurred."),

    # --------------------------------------------------------------------- SQL
    q("sq-01", "SQL", "Querying basics", "Easy",
      "Which clause filters individual rows before any grouping happens?",
      ["HAVING", "WHERE", "ORDER BY", "LIMIT"], 1,
      "WHERE filters rows before GROUP BY is applied. HAVING filters groups afterwards."),
    q("sq-02", "SQL", "Querying basics", "Easy",
      "Which keyword removes duplicate rows from a query's result?",
      ["UNIQUE", "DIFFERENT", "DISTINCT", "SINGLE"], 2,
      "SELECT DISTINCT returns each unique row once. UNIQUE is a constraint on a column, not a query keyword."),
    q("sq-03", "SQL", "Joins", "Easy",
      "Which join returns every row from the left table, plus matching rows from the right table (with NULLs where there is no match)?",
      ["INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "CROSS JOIN"], 1,
      "A LEFT JOIN keeps all rows from the left table and fills the right table's columns with NULL when nothing matches."),
    q("sq-04", "SQL", "Joins", "Easy",
      "An INNER JOIN between tables A and B returns:",
      ["Only rows in A with no match in B", "All rows from both A and B", "Every combination of rows from A and B", "Only rows that have a match in both tables"], 3,
      "INNER JOIN keeps only the rows where the join condition matches in both tables."),
    q("sq-05", "SQL", "Aggregation", "Medium",
      "Which clause filters groups after GROUP BY has been applied?",
      ["WHERE", "ORDER BY", "HAVING", "DISTINCT"], 2,
      "HAVING applies conditions to aggregated groups, for example `HAVING COUNT(*) > 5`. WHERE cannot use aggregate results."),
    q("sq-06", "SQL", "Aggregation", "Medium",
      "What does `COUNT(*)` count?",
      ["All rows in the group or result, including rows that contain NULLs", "Only non-NULL values in the first column", "Only distinct rows", "The number of columns in the table"], 0,
      "`COUNT(*)` counts rows regardless of NULLs. `COUNT(column)` skips NULLs in that column."),
    q("sq-07", "SQL", "Design & performance", "Easy",
      "What does a PRIMARY KEY guarantee?",
      ["The column is always stored in sorted order", "The column may contain duplicates but never NULL", "The table can only contain one row", "Every row can be uniquely identified (values are unique and not NULL)"], 3,
      "A primary key's values must be unique and non-NULL, so each row can be identified unambiguously."),
    q("sq-08", "SQL", "Design & performance", "Medium",
      "What is the main trade-off of adding an index to a column?",
      ["Writes get faster and reads get slower", "It removes the need for a primary key", "Queries filtering on that column can be faster, but writes get slower and storage use grows", "It makes the column safe from NULL values"], 2,
      "Indexes speed up lookups on the indexed column, but every insert or update must also maintain the index, and the index takes space."),

    # -------------------------------------------------------------- Statistics
    q("st-01", "Statistics", "Descriptive statistics", "Easy",
      "A dataset has a few extremely large outliers. Which measure of central tendency is least affected by them?",
      ["Mean", "Midrange (the average of the minimum and maximum)", "Root mean square", "Median"], 3,
      "The median depends only on the middle of the sorted values, so extreme outliers barely move it. The mean is pulled towards them."),
    q("st-02", "Statistics", "Descriptive statistics", "Easy",
      "What does the standard deviation measure?",
      ["The most frequent value", "The spread of values around the mean", "The middle value of the sorted data", "The difference between the largest and smallest value"], 1,
      "Standard deviation describes how far values typically sit from the mean. A larger value means more spread."),
    q("st-03", "Statistics", "Probability", "Easy",
      "Events A and B are independent, with P(A) = 0.5 and P(B) = 0.4. What is P(A and B)?",
      ["0.2", "0.9", "0.1", "0.45"], 0,
      "For independent events, P(A and B) = P(A) × P(B) = 0.5 × 0.4 = 0.2."),
    q("st-04", "Statistics", "Probability", "Easy",
      "A fair six-sided die is rolled once. What is the probability of an even number?",
      ["1/6", "1/3", "2/3", "1/2"], 3,
      "Three of the six equally likely outcomes (2, 4, 6) are even, so the probability is 3/6 = 1/2."),
    q("st-05", "Statistics", "Hypothesis testing", "Medium",
      "A test gives a p-value of 0.03. What does that mean?",
      ["There is a 3% chance the null hypothesis is true", "The effect size is 3%", "If the null hypothesis were true, results at least this extreme would occur about 3% of the time", "The test is 97% accurate"], 2,
      "A p-value is the probability of seeing data at least this extreme if the null hypothesis were true. It is not the probability that the null hypothesis is true."),
    q("st-06", "Statistics", "Hypothesis testing", "Medium",
      "A Type I error occurs when you:",
      ["Reject a true null hypothesis", "Fail to reject a false null hypothesis", "Use a sample that is too small", "Choose the wrong significance level on purpose"], 0,
      "A Type I error is a false positive: rejecting a null hypothesis that is actually true. Its probability is the significance level (alpha)."),
    q("st-07", "Statistics", "Distributions & correlation", "Easy",
      "In a normal distribution, roughly what percentage of values lie within one standard deviation of the mean?",
      ["50%", "95%", "99.7%", "68%"], 3,
      "The 68-95-99.7 rule: about 68% within one standard deviation, 95% within two, and 99.7% within three."),
    q("st-08", "Statistics", "Distributions & correlation", "Medium",
      "Ice cream sales and drowning incidents are strongly positively correlated. The most likely explanation is:",
      ["Ice cream causes drowning", "Drowning causes people to buy ice cream", "A confounding factor, such as hot weather, drives both", "A measurement error"], 2,
      "Correlation does not imply causation. Hot weather increases both ice cream sales and swimming, which explains the link."),

    # -------------------------------------------------------- Machine Learning
    q("ml-01", "Machine Learning", "Core concepts", "Easy",
      "Which task is an example of supervised learning?",
      ["Grouping customers into segments without any labels", "Predicting house prices from past sales with known prices", "Compressing a dataset into fewer features", "Spotting unusual patterns with no examples"], 1,
      "Supervised learning trains on labelled examples, here past sales with known prices, to predict a target for new data."),
    q("ml-02", "Machine Learning", "Core concepts", "Medium",
      "A model scores 99% on its training data but only 70% on unseen data. This most likely indicates:",
      ["Underfitting", "A perfectly generalised model", "Normal behaviour for every model", "Overfitting"], 3,
      "A large gap between training and unseen performance means the model has memorised the training data instead of learning patterns that generalise."),
    q("ml-03", "Machine Learning", "Model evaluation", "Easy",
      "Why do we hold out a test set?",
      ["To make training faster", "To remove outliers", "To estimate how the model performs on data it has not seen", "To increase the amount of training data"], 2,
      "A held-out test set gives an honest estimate of how the model will behave on new data."),
    q("ml-04", "Machine Learning", "Model evaluation", "Medium",
      "A spam filter should rarely mark real emails as spam. Which metric matters most for that goal?",
      ["Precision of the spam class", "Recall of the spam class", "Training time", "Number of features"], 0,
      "Precision measures how many emails flagged as spam really are spam. High precision means few real emails are wrongly flagged."),
    q("ml-05", "Machine Learning", "Algorithms", "Easy",
      "Which algorithm groups unlabelled data into k clusters by minimising the distance to cluster centres?",
      ["Linear regression", "Decision tree", "k-means", "Logistic regression"], 2,
      "k-means is an unsupervised clustering algorithm that assigns points to the nearest of k centres and updates the centres repeatedly."),
    q("ml-06", "Machine Learning", "Algorithms", "Easy",
      "Logistic regression is mainly used for:",
      ["Predicting continuous values such as prices", "Clustering unlabelled data", "Reducing dimensionality", "Classification, such as predicting the probability of a class"], 3,
      "Despite its name, logistic regression is a classification model that outputs the probability of a class."),
    q("ml-07", "Machine Learning", "Data preparation", "Medium",
      "Why does feature scaling matter for distance-based algorithms such as k-nearest neighbours?",
      ["Features with larger numeric ranges would dominate the distance", "It reduces the memory the model uses", "It fills in missing values", "It converts categories into numbers"], 0,
      "Distances are computed across all features, so a feature measured in thousands would swamp one measured in single digits unless they are put on comparable scales."),
    q("ml-08", "Machine Learning", "Data preparation", "Medium",
      "Data leakage happens when:",
      ["The dataset is too small", "The model is trained for too many epochs", "Information from the test set or the future leaks into training", "The model has too many parameters"], 2,
      "Leakage lets the model see information it would not have at prediction time, which inflates evaluation scores and fails in production."),

    # -------------------------------------------------------------- JavaScript
    q("js-01", "JavaScript", "Variables & types", "Easy",
      "Which declaration creates a block-scoped variable that cannot be reassigned?",
      ["var", "let", "const", "static"], 2,
      "`const` is block-scoped and cannot be reassigned. `let` is block-scoped but can be reassigned, and `var` is function-scoped."),
    q("js-02", "JavaScript", "Variables & types", "Medium",
      "What does `typeof null` return?",
      ["'object'", "'null'", "'undefined'", "'number'"], 0,
      "It is a long-standing quirk of the language: `typeof null` returns 'object'."),
    q("js-03", "JavaScript", "Functions & scope", "Medium",
      "What is a closure?",
      ["A function that runs as soon as it is defined", "A function together with the variables from the scope where it was created", "A method that stops a loop", "A way to close a connection"], 1,
      "A closure is a function that keeps access to the variables of its surrounding scope, even after that scope has finished running."),
    q("js-04", "JavaScript", "Functions & scope", "Medium",
      "Which of these does an arrow function NOT have of its own?",
      ["A return value", "Parameters", "Default parameter values", "Its own `this` binding"], 3,
      "Arrow functions take `this` from the surrounding scope instead of defining their own."),
    q("js-05", "JavaScript", "Async JavaScript", "Medium",
      "What does `await` do inside an async function?",
      ["Cancels the promise", "Blocks the entire browser until the promise settles", "Pauses only that function until the promise settles, without blocking other code", "Converts the promise into a callback"], 2,
      "`await` suspends the async function until the promise settles, while the rest of the program keeps running."),
    q("js-06", "JavaScript", "Async JavaScript", "Medium",
      "Which method waits for ALL promises in an array to fulfil (and rejects if any one rejects)?",
      ["Promise.race", "Promise.any", "Promise.resolve", "Promise.all"], 3,
      "`Promise.all` fulfils with every result once all promises fulfil, and rejects as soon as one rejects."),
    q("js-07", "JavaScript", "Arrays & objects", "Easy",
      "Which array method returns a NEW array containing only the elements that pass a test?",
      ["filter", "map", "forEach", "reduce"], 0,
      "`filter` keeps elements for which the callback returns true. `map` transforms every element, and `forEach` returns nothing."),
    q("js-08", "JavaScript", "Arrays & objects", "Easy",
      "What does `[1, 2, 3].map(x => x * 2)` return?",
      ["[1, 2, 3]", "[2, 4, 6]", "6", "undefined"], 1,
      "`map` returns a new array with the callback applied to each element: [2, 4, 6]."),

    # ----------------------------------------------------------------- MongoDB
    q("mg-01", "MongoDB", "Data modelling", "Easy",
      "In MongoDB, a single record in a collection is stored as a:",
      ["Row", "Tuple", "Document", "Node"], 2,
      "MongoDB stores data as documents (JSON-like BSON) grouped into collections."),
    q("mg-02", "MongoDB", "Data modelling", "Medium",
      "When is embedding a sub-document inside its parent usually a good choice?",
      ["When the child data is large and updated independently by many parents", "When the child data must never be queried", "When you need to join data across databases", "When the child data is small and almost always read together with the parent"], 3,
      "Embedding suits small data that is read together with its parent, because one read returns everything. Large or independently updated data is usually better referenced."),
    q("mg-03", "MongoDB", "Querying", "Easy",
      "Which query finds all users older than 30?",
      ["db.users.find({ age: { $gt: 30 } })", "db.users.find({ age > 30 })", "db.users.select({ age: 30 })", "db.users.find({ age: { $more: 30 } })"], 0,
      "Comparison operators go inside the field's filter document: `$gt` means greater than."),
    q("mg-04", "MongoDB", "Querying", "Medium",
      "Which operation changes specific fields on the first matching document without replacing the whole document?",
      ["replaceOne with a new document", "updateOne with $set", "insertOne", "deleteOne"], 1,
      "`updateOne` with `$set` modifies only the listed fields. `replaceOne` swaps the entire document."),
    q("mg-05", "MongoDB", "Aggregation", "Easy",
      "In an aggregation pipeline, which stage groups documents and computes values such as totals or averages?",
      ["$match", "$project", "$sort", "$group"], 3,
      "`$group` collects documents by a key and applies accumulators like `$sum` and `$avg`."),
    q("mg-06", "MongoDB", "Aggregation", "Medium",
      "Why is it usually best to put `$match` early in an aggregation pipeline?",
      ["It reduces the number of documents the later stages have to process", "It sorts the output automatically", "It is required for `$group` to work", "It converts documents to JSON"], 0,
      "Filtering first means later stages work on fewer documents, and an early `$match` can also use indexes."),
    q("mg-07", "MongoDB", "Indexing & performance", "Easy",
      "What is the main benefit of an index on a field you query often?",
      ["It makes every document smaller", "It encrypts the indexed field", "Queries on that field can avoid scanning the whole collection", "It prevents duplicate documents automatically"], 2,
      "Without an index MongoDB scans every document. An index lets it jump straight to the matching ones."),
    q("mg-08", "MongoDB", "Indexing & performance", "Medium",
      "Which index type would you use to guarantee that no two documents share the same email?",
      ["A text index", "A unique index", "A geospatial index", "A TTL index"], 1,
      "A unique index rejects inserts or updates that would create a duplicate value in the indexed field."),
]


async def seed():
    for question in QUESTIONS:
        await db.questions.update_one(
            {"question_id": question["question_id"]},
            {"$set": question},
            upsert=True,
        )
    skills = sorted({question["skill"] for question in QUESTIONS})
    print(f"Done. {len(QUESTIONS)} questions seeded across {len(skills)} skills: {', '.join(skills)}.")


if __name__ == "__main__":
    asyncio.run(seed())
EOF