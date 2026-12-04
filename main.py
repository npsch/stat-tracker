from bakery import assert_equal
from drafter import *
from dataclasses import dataclass
#website styling
set_website_style("water")
set_website_title("Stat Tracker")
set_site_information(
    author="Nancy Schindler",
    description="Keep score and stats for your hockey game.",
    sources="",
    planning=[],
    links=[]
)
hide_debug_information()
set_website_framed(False)
#class definitions
@dataclass
class Player:
    name: str #player's name
    number: int #player's jersey number
    goals: int #number of goals scored
    assists: int #number of assists
    is_goalie: bool #indicates if the player is a goalie
@dataclass
class Goal:
    is_home: bool #indicates which team scored
    period: int #period goal scored in
    time: str #how far into period goal was scored
    scorer: int #number of player who scored the goal
    assist1: int #number of player who had primary assist or -1 if none
    assist2: int #number of player who had secondary assist or -1 if none
@dataclass
class State:
    roster: list[Player] #teams roster list of player instances
    is_home: bool #indicates if home or away team
    shots: int #total shots on goal by team
    goals: list[Goal] #total goals by team
home = State([], True, 0, [])
away = State([], False, 0, [])
home.opponent = away
away.opponent = home
#helper functions
def get_team(state:State, is_home:bool)-> State:
    """return if home or away team
    args:
        state: current state of program
        is_home: whether team is home or away
    returns:
        State: team being searched for"""
    if state.is_home == is_home:
        return state
    return state.opponent
def find_player(team:State, number:int)->Player:
    """find player on team using jersey number
    args:
        team: team looking for player on
        number: number of player looking for
    returns:
        Player instance according to number
        None if player has not been added to roster"""
    for player in team.roster:
        if player.number == number:
            return player
    return None
def get_player_options(team: State) -> list[str]:
    """Make dropdown of jersey numbers
    args:
        team: team want dropdown for
    returns:
        list[str] of numbers of players
        None if no players have been added to roster"""
    options = []
    for player in team.roster:
        options.append(str(player.number))
    return options
    return None
def add_player(team:State, name:str, number:int, is_goalie:bool):
    """add new player to teams roster
    args:
        team: team want to add player to
        name: name of player
        number: players jersey number
        is_goalie: whether or not the player is a goalie or not
    returns:
        does not return any value"""
    player = Player(name, number, 0, 0, is_goalie)
    team.roster.append(player)
def add_goal(team:State, period:int, time:str, scorer_num:int, assist1_num:int,
             assist2_num:int)->bool:
    """record a goal and update player stats
    args:
        team: team want to add goal to
        period: period of game goal scored in
        time: what time the goal was scored at
        scorer_num: number of player that scored
        assist1_num: number of player with first assist
        assist2_num: number of player with second assist
    returns:
        True if all input information is valid
        False if invalid information is enterd"""
    scorer = find_player(team, scorer_num)
    if scorer is None:
        return False
    assist1= None
    assist2= None
    if assist1_num != -1:
        assist1 = find_player(team, assist1_num)
    if assist2_num != -1:
        assist2 = find_player(team, assist2_num)
    #check assists are on team
    if assist1_num != -1 and assist1 is None:
        return False
    if assist2_num != -1 and assist2 is None:
        return False
    #check player doesnt assist own goal
    if assist1_num == scorer_num or assist2_num == scorer_num:
        return False
    #check both assists arent same player
    if assist1_num != -1 and assist1_num == assist2_num:
        return False
    goal = Goal(team.is_home, period, time, scorer_num, assist1_num, assist2_num)
    team.goals.append(goal)
    team.shots += 1
    scorer.goals += 1
    if assist1 is not None:
        assist1.assists += 1
    if assist2 is not None:
        assist2.assists += 1
    return True
def get_roster(team:State)->list[str]:
    """create a list of players
    args:
        team: team want to create list of players for
    returns:
        list[str] of players formatted to be legible"""
    roster = []
    for player in team.roster:
        if player.is_goalie:
            position = "Goalie"
        else:
            position = "Skater"
        """uses f-string technique to create a string using variables of varying types"""
        roster.append(f"#{player.number} {player.name} ({position})")
    return roster
def get_scoring_report(team:State)->list[str]:
    """turns each players stat lines into strings
    args:
        team: team want to get scoring for
    returns:
        list[str] of players stat lines, only includes players with points"""
    report = []
    for player in team.roster:
        if player.goals > 0 or player.assists > 0:
            points = player.goals + player.assists
            report.append(f"#{player.number} {player.name}: "
                          f"{player.goals}G, {player.assists}A, {points}TP\n"
                          )
    return report
def get_goal_history(team:State)->list[str]:
    """turn each goal scored by team into string
    args:
        team: team you want to get goal history for
    returns:
        list[str] of information for each goal scored by team"""
    history = []
    for goal in team.goals:
        scorer = find_player(team, goal.scorer)
        if scorer is not None:
            description = (f"Period {goal.period}, {goal.time} "
                           f"#{scorer.number} {scorer.name}")
            if goal.assist1 ==-1 and goal.assist2==-1:
                description += ", Unassisted"
            if goal.assist1 != -1:
                assist = find_player(team, goal.assist1)
                if assist is not None:
                    description += f", #{assist.number} {assist.name}"
            if goal.assist2 != -1:
                assist = find_player(team, goal.assist2)
                if assist is not None:
                    description += f", #{assist.number} {assist.name}"
            history.append(description + "\n")
    return history
def calculate_saves(opponent:State)->int:
    """Calculate saves made by a team's goalie
    args:
        t
    returns:
    """
    return max(0,opponent.shots - len(opponent.goals))
def calculate_save_percentage(opponent: State) -> float:
    """Calculate save percentage for a team's goalie.
    args:
        team
    returns:"""
    if opponent.shots == 0:
        return 0.0
    saves = opponent.shots - len(opponent.goals)
    return (saves / opponent.shots) * 100
#route functions
@route
def start_page(state:State)->Page:
    return Page(state, [
        Header("HOCKEY GAME STAT TRACKER"),
        "Keep track of your hockey game!",
        Button("New Game", "index")
        ])
@route
def index(state: State):
    home_roster = []
    away_roster = []
    for player in get_roster(state):
        home_roster.append(player + "\n")
    for player in get_roster(state.opponent):
        away_roster.append(player + "\n")
    return Page(state, [
        Header("TEAM SETUP"),
        bold("HOME TEAM:\n"),
        *home_roster,
        Link("\nAdd Home Player", "home_add_player"),
        bold("\nAWAY TEAM:\n"),
        *away_roster,
        Link("\nAdd Away Player\n", "away_add_player"),
        LineBreak(),
        Button("Start Game", "scoreboard")
    ])
@route
def home_add_player(state:State)->Page:
    return Page(state, [
        Link("<Back", "index"),
        Header("ADD HOME PLAYER"),
        "Player name:",
        TextBox("name"),
        "\nJersey number:",
        TextBox("number"),
        "\nIs this player a goalie?",
        CheckBox("is_goalie"),
        Button("Add Player", "save_home_player")
        ])
@route
def save_home_player(state:State, name:str, number:str, is_goalie:bool)->Page:
    if name != "" and number.isdigit():
        jersey_number = int(number)
        if find_player(state, jersey_number) is None:
            add_player(state, name, jersey_number, is_goalie)
            return Page(state, [
                Header("Home player added!"),
                Button("Add Another Player", "home_add_player"),
                Link("Back to Team Setup", "index")
                ])
    return Page(state, [
        Header("Invalid player information or jersey number already used."),
        Button("Try Again", "home_add_player"),
        Link("Back to Team Setup", "index")
        ])
@route
def away_add_player(state:State)->Page:
    return Page(state, [
        Link("<Back", "index"),
        Header("ADD AWAY PLAYER"),
        "Player name:",
        TextBox("name"),
        "\nJersey number:",
        TextBox("number"),
        "\nIs this player a goalie?",
        CheckBox("is_goalie"),
        Button("Add Player", "save_away_player")
    ])
@route
def save_away_player(state: State, name: str, number: str, is_goalie: bool):
    away = state.opponent
    if name != "" and number.isdigit():
        jersey_number = int(number)
        if find_player(away, jersey_number) is None:
            add_player(away, name, jersey_number, is_goalie)
            return Page(state, [
                Header("Away player added!"),
                Button("Add Another Player", "away_add_player"),
                Link("Back to Team Setup", "index")
            ])
    return Page(state, [
        Header("Invalid player information or jersey number already used."),
        Button("Try Again", "away_add_player"),
        Link("Back to Team Setup", "index")
    ])
@route
def scoreboard(state: State):
    away = state.opponent
    return Page(state, [
        Link("\n<-Back to Team Setup", "index"),
        Header("SCOREBOARD"),
        bold("HOME\n"),
        Header(f"{len(state.goals)}"),
        f"Shots: {state.shots}",
        Button("+1 Shot", "add_home_shot"),
        LineBreak(),
        Button("Add Home Goal", "home_add_goal"),
        bold("\nAWAY\n"),
        Header(f"{len(away.goals)}"),
        f"Shots: {away.shots}",
        Button("+1 Shot", "add_away_shot"),
        LineBreak(),
        Button("Add Away Goal", "away_add_goal"),
        "\n",
        Button("Game Report", "game_report")
    ])
@route
def home_add_goal(state: State):
    if len(state.roster) == 0:
        return Page(state, [
            Header("Add Home players before recording a goal."),
            Link("Add Home Player\n", "home_add_player"),
            Link("Back to Scoreboard", "scoreboard")
        ])
    players = get_player_options(state)
    assists = ["-1"] + players
    return Page(state, [
        Header("HOME GOAL!"),
        "Scorer:",
        SelectBox("scorer", players),
        "Assist 1 (-1 if none):",
        SelectBox("assist1", assists),
        "Assist 2 (-1 if none):",
        SelectBox("assist2", assists),
        "Time remaining (MM:SS):",
        TextBox("time"),
        "Period:",
        SelectBox("period", ["1", "2", "3", "4"]),
        Button("Add Goal", "save_home_goal"),
        Link("Back to Scoreboard", "scoreboard")
    ])
@route
def save_home_goal(state: State, scorer: str,
                   assist1: str, assist2: str,
                   time: str, period: str):
    if time != "":
        success = add_goal(
            state,
            int(period),
            time,
            int(scorer),
            int(assist1),
            int(assist2)
        )
    else:
        success = False
    if success and time != "":
        return Page(state, [
            Header("HOME GOAL ADDED!"),
            Button("Back to Scoreboard", "scoreboard"),
            Link("Add Another Home Goal", "home_add_goal")
        ])
    return Page(state, [
        Header("Invalid goal information."),
        Button("Try Again", "home_add_goal"),
        Link("Back to Scoreboard", "scoreboard")
    ])
@route
def away_add_goal(state: State):
    away = state.opponent
    if len(away.roster) == 0:
        return Page(state, [
            Header("Add Away players before recording a goal."),
            Link("Add Away Player\n", "away_add_player"),
            Link("Back to Scoreboard", "scoreboard")
        ])
    players = get_player_options(away)
    assists = ["-1"] + players
    return Page(state, [
        Header("AWAY GOAL!"),
        "Scorer:",
        SelectBox("scorer", players),
        "Assist 1 (-1 if none):",
        SelectBox("assist1", assists),
        "Assist 2 (-1 if none):",
        SelectBox("assist2", assists),
        "Time remaining (MM:SS):",
        TextBox("time"),
        "Period:",
        SelectBox("period", ["1", "2", "3", "4"]),
        Button("Add Goal", "save_away_goal"),
        Link("Back to Scoreboard", "scoreboard")
    ])


@route
def save_away_goal(state: State, scorer: str,
                   assist1: str, assist2: str,
                   time: str, period: str):
    away = state.opponent
    if time != "":
        success = add_goal(
            away,
            int(period),
            time,
            int(scorer),
            int(assist1),
            int(assist2)
        )
    else:
        success = False
    if success and time != "":
        return Page(state, [
            Header("AWAY GOAL ADDED!"),
            Button("Back to Scoreboard", "scoreboard"),
            Link("Add Another Away Goal", "away_add_goal")
        ])
    return Page(state, [
        Header("Invalid goal information."),
        Button("Try Again", "away_add_goal"),
        Link("Back to Scoreboard", "scoreboard")
    ])
@route
def add_home_shot(state: State):
    state.shots += 1
    return scoreboard(state)
@route
def add_away_shot(state: State):
    state.opponent.shots += 1
    return scoreboard(state)
@route
def game_report(state: State):
    home = state
    away = state.opponent
    home_saves = calculate_saves(away)
    away_saves = calculate_saves(home)
    home_save_pc = calculate_save_percentage(away)
    away_save_pc = calculate_save_percentage(home)
    return Page(state, [
        Header("FINAL GAME REPORT"),
        Header(f"HOME: {len(home.goals)}\t AWAY: {len(away.goals)}\n"),
        bold("HOME TEAM SCORING\n"),
        *get_scoring_report(home),
        bold("AWAY TEAM SCORING\n"),
        *get_scoring_report(away),
        bold("HOME GOAL HISTORY\n"),
        *get_goal_history(home),
        bold("AWAY GOAL HISTORY\n"),
        *get_goal_history(away),
        bold("TOTAL SHOTS\n"),
        f"Home: {home.shots}\n",
        f"Away: {away.shots}\n",
        bold("GOALIE STATS:\n"),
        f"Home goalie(s): {home_saves} saves, {home_save_pc:.1f}%\n",
        f"Away goalie(s): {away_saves} saves, {away_save_pc:.1f}%\n",
        Button("New Game", "new_game")
    ])
@route
def new_game(state:State)->Page:
    away = state.opponent
    state.roster = []
    state.shots = 0
    state.goals = []
    away.roster = []
    away.shots = 0
    away.goals = []
    return index(state)
#unit tests
#test instances
test_home = State([], True, 0, [])
test_away = State([], False, 0, [])
test_home.opponent = test_away
test_away.opponent = test_home
shaw = Player("Shaw", 2, 0, 0, False)
ella = Player("Ella", 15, 0, 0, False)
charlie = Player("Charlie", 35, 0, 0, True)
mel = Player("Melanie", 5, 0, 0, False)
sav = Player("Savannah", 4, 0, 0, False)
molly = Player("Molly", 13, 0, 0, True)
test_home.roster.append(shaw)
test_home.roster.append(ella)
test_home.roster.append(charlie)
test_away.roster.append(mel)
test_away.roster.append(sav)
test_away.roster.append(molly)
#test functions
assert_equal(get_team(test_home, True), test_home)
assert_equal(get_team(test_away, False), test_away)
assert_equal(find_player(test_home, 2), shaw)
assert_equal(find_player(test_home, 15), ella)
assert_equal(find_player(test_home, 99), None)
assert_equal(find_player(test_away, 4), sav)
assert_equal(find_player(test_away, 13), molly)
assert_equal(get_player_options(test_home), ["2","15","35"])
assert_equal(get_player_options(test_away),["5","4","13"])


start_server(home)

