# DS 2002 Capstone: ACC Reality Check

Our project combines ESPN game results and player statistics with Bart Torvik basketball ratings to evaluate whether the records of all 18 ACC men's basketball teams accurately reflect their performance.

## Team Members and Responsibilities

| Team Member | Responsibilities |
|---|---|
| Safaa Mahbub | Torvik data collection, cleaning, ratings snapshots, and team-name crosswalk |
| Norah Munoz | ESPN API collection, game summaries, player box scores, and data transformation |
| Samikksha Kumar | SQLite database design, SQL queries, data analysis, and Charts 1–4 |
| Prabhnoor Kaur | FastAPI development, API endpoints, and PythonAnywhere deployment |

## Data Sources

### Bart Torvik

- [Basketball Ratings CSV](https://barttorvik.com/2027_team_results.csv)
- Snapshot dates: December 1 and December 5–14, 2026.
- Total snapshots: 11
- Each snapshot contains 365 Division I teams.

### ESPN Men's College Basketball API

- [Scoreboard API](https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard)
- [Game Summary API](https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/summary)
- Game coverage: November 1 through December 12, 2026.
- Total completed games: 202

## How to Run the Notebook

1. Open the .ipynb notebook in this repository.
2. Click the Open in Colab button.
3. Connect to a Python runtime.
4. Select Runtime > Run all.
5. Allow all cells to finish executing in order.

The notebook clones the GitHub repository, reads the saved Torvik snapshots, and uses cached ESPN responses when available. It retrieves missing ESPN responses, cleans and transforms the data, populates the SQLite database, executes six analytical SQL queries, and generates four visualizations.

An internet connection is required to access the repository, retrieve any missing data, and call the published API.

## Database Structure

The SQLite database is stored in `database/acc.db` and contains six tables.

| Table | Description | Row Count |
|---|---|---:|
| teams | Unique teams appearing in the ESPN dataset | 166 |
| team_crosswalk | Matches between ESPN and Torvik team names | 166 |
| ratings | Historical Torvik ratings by team and snapshot date | 4,015 |
| games | Completed games and final scores | 202 |
| team_games | Team-level statistics for each game | 404 |
| player_games | Individual player statistics for each game | 4,383 |

## Presentation

- [Presentation Slides](https://docs.google.com/presentation/d/1PHvT5--OvgZJnXrb2Xmw2H-9Pi7uzj045Hef2YtW1Ok/edit)
- [Presentation Video:](https://drive.google.com/file/d/1MHevsoOCcun6-JKOw3B3rHdv-OUuhrJ9/view?usp=sharing)

## 11. Key Findings

*The full answers, with queries and charts, are in section 4 of the notebook.*

- **Record vs. Rating:** Virginia and Pittsburgh both won 10 of 11 games, but Virginia's efficiency margin (27.28) was far higher than Pittsburgh's (13.85). Duke had the highest margin in the ACC (28.22).
- **Strength of Opponents:** Louisville faced the strongest opponents (average opponent Barthag 0.7248) and Syracuse the weakest (0.4222).
- **Close Games and Recent Form:** Notre Dame and SMU each won three close games. Syracuse improved the most over the season (11.6 to 18.4 points of average margin), and Virginia Tech declined the most (21.0 to 0.8).
- **Pace and Efficiency:** Georgia Tech played the fastest (74.71 possessions per game) and Boston College the slowest (63.60). Louisville's adjusted ratings were much better than its raw numbers because of its schedule.
- **Leading Scorers:** Florida State depended on its top scorer the most (23.83% of team points) and Syracuse the least (14.04%).
- **Rating Predictions:** The higher-rated team won 37 of 45 games (82.22%).

## Reflection Questions

### 1. The Crosswalk - Safaa Mahbub

Which names failed to match, how did you fix them, and what would have happened to your answers if one ACC school had gone unmatched?

**Response:**

When matching ESPN team names with Bart Torvik team names, **11** ESPN team names initially failed to match after normalization: Adams State, American University, Loyola Maryland, Miami, Ole Miss, Texas A&M-Corpus Christi, UAlbany, UConn,Bethune-Cookman, Long Island University, and SE Louisiana. To address these mismatches, we manually mapped 10 teams to their corresponding Torvik names: American University to American, Bethune-Cookman to Bethune Cookman, Long Island University to LIU, Loyola Maryland to Loyola MD, Miami to Miami FL, Ole Miss to Mississippi, SE Louisiana to Southeastern Louisiana, Texas A&M-Corpus Christi to Texas AM Corpus Chris, UAlbany to Albany, and UConn to Connecticut. Adams State remained unmatched because it was not included in Bart Torvik's dataset of 365 Division I teams. Therefore, out of 166 ESPN teams, 165 teams were able to be matched to the torvik data. After applying these corrections, all 18 ACC teams had matching records in the crosswalk. If an ACC school had remained unmatched, its ESPN game results could not have been properly connected to its Torvik ratings. This would have affected analyses involving efficiency margins, strength of schedule, and other comparisons between game results and team ratings.

### 2. A Pipeline Decision - Norah Munoz

Choose one decision, such as how you handled unrated opponents, how you estimated possessions, or how you assigned game dates. What else could you have done, and how might your results have changed?

**Response:**

One decision we made was to convert the game dates from UTC to Eastern time. ESPN provides game start times in UTC, which means that some evening games show up as being played the next day. When we collected data from November 1 to December 12, we found that 129 out of 202 games had a different date after converting to Eastern time. We could have kept the original UTC dates, but this would have caused some games to be grouped under the wrong day and could have affected which Torvik ratings we used to predict game outcomes. We decided to use Eastern time so that our game dates would be accurate and consistent throughout the project.

### 3. Trust - Prabhnoor Kaur

If your pipeline ran automatically every morning for the rest of the season, what would break first, and how would you find out?

**Response:**

I think the Torvik download would break first if our pipeline ran automatically every morning. When we tried downloading the Torvik CSV from Colab, the site returned a 403 error even though the link worked in a browser. We had to manually save and upload each snapshot, so an automatic run could miss a day, and we can't get that data back later. This would affect Question 6. ESPN could also cause issues because its JSON is undocumented and its structure could change. The API could also become outdated if no one uploads a new acc.db to PythonAnywhere and reloads it. If the database is missing, every route fails. We could catch these issues by checking row counts and snapshot dates after each run, keeping our assertions for missing fields, and testing /games with yesterday's date after each upload.

### 4. Your Numbers and Torvik's - Samikksha Kumar

Describe a place where your own calculation and Torvik's rating told different stories. Which did you believe, and why?

**Response:**

One team that stood out to me was Louisville. When I calculated each team's winning percentage, Louisville had won only 7 of its 11 games, giving it a winning percentage of 63.64%. Based on its record alone, I would not have expected Louisville to have the fourth highest efficiency margin in the ACC.

I noticed a similar difference when comparing our calculated offensive and defensive efficiencies with Torvik's adjusted ratings. Louisville scored 116.90 points and allowed 106.01 points per 100 possessions based on our calculations. Torvik's adjusted ratings showed that Louisville scored 121.03 points and allowed 97.57 points per 100 possessions against an average opponent.

After looking at the strength of schedule analysis, this difference made more sense to me. Louisville had the highest average opponent Barthag in the ACC at 0.7248. Since Louisville consistently faced relatively strong opponents, I would trust Torvik's adjusted ratings more when comparing Louisville's overall ability with other teams. Our calculations were still useful for understanding what actually happened in those games, but they did not account for differences in the difficulty of each team's schedule.

### 5. Teamwork

How did your team divide the work, and what would you change with another week?

**Response:**

We split the work by stage of the pipeline. One teammate collected the Torvik ratings and built the team-name crosswalk, another handled the ESPN data, another built the database, queries, and charts, and the last built and deployed the API. With another week, we would start saving Torvik snapshots earlier in November so Question 6 could cover more of the season. We would also combine the notebook sections sooner and agree on data cutoff dates from the start. This would make the final run cleaner and ensure all our results used the same data.

### The published API

**Live API:** https://prabhnoor14.pythonanywhere.com (docs at /docs)

Built with FastAPI and hosted on PythonAnywhere, using the data in acc.db.

| Route | What it returns |
|---|---|
| /teams | All 18 ACC teams: record, efficiency margin, average opponent Barthag, label |
| /teams/{team} | One team's summary and last five games (404 if not found) |
| /games?date=YYYY-MM-DD | Games on that Eastern date |
| /matchup?a=...&b=... | Both teams' ratings and the favorite |
| /leaders?stat=... | Top ACC players per game (400 if stat is invalid) |

The API is a Python file, main.py, that answers each route by running a SQL query on our acc.db database and sending back the result as JSON. It was uploaded to PythonAnywhere with a copy of the database, so it keeps working without contacting ESPN or Torvik.
