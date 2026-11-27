-- Schema for Text-to-SQL generation prompt
-- Source DB: ipl_db.sqlite3

CREATE TABLE "deliveries" ("match_id" TEXT, "inning" TEXT, "batting_team" TEXT, "bowling_team" TEXT, "over" TEXT, "ball" TEXT, "batter" TEXT, "bowler" TEXT, "non_striker" TEXT, "batsman_runs" TEXT, "extra_runs" TEXT, "total_runs" TEXT, "extras_type" TEXT, "is_wicket" TEXT, "player_dismissed" TEXT, "dismissal_kind" TEXT, "fielder" TEXT);

CREATE TABLE "matches" ("id" TEXT, "season" TEXT, "city" TEXT, "date" TEXT, "match_type" TEXT, "player_of_match" TEXT, "venue" TEXT, "team1" TEXT, "team2" TEXT, "toss_winner" TEXT, "toss_decision" TEXT, "winner" TEXT, "result" TEXT, "result_margin" TEXT, "target_runs" TEXT, "target_overs" TEXT, "super_over" TEXT, "method" TEXT, "umpire1" TEXT, "umpire2" TEXT);

