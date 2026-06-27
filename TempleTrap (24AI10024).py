"""
Sides of tiles are      0
                      3   1
                        2
Inputting test cases
the tiles are in manner
[A,B,C   with positions as  -1[0,1,2,
 D,E,F                         3,4,5,
 G,H,I]                        6,7,8]

-1 is the goal state

eache Tile has foloowing arguments
Tile(name,top_open,ground_open,has_hole,has_stairs,floor,is_blank)
name is same as name of tile i.e.A,B,C,D (not any use though)
top_open: its a list of sides that are open at floor 1
ground_open: its a list of sides that are open at floor 0
has_hole:boolean if tile has hole or not
has_stairs:boolean if tile has stairs or not
floor: 0 if ground else 1
is_blank: only  true for blank tile else 0

enter these in TILE_PROPERTIES in starting just like the example

now make start = (('A','B','C','D','E','F','G','H','I'), pawn_pos)
pawn_pos = 0...8 the initial position of pawn

"""

import heapq
from collections import  namedtuple
import copy

# Each tile is named A-H with its properties defined
Tile = namedtuple('Tile', ['name', 'top_open', 'ground_open', 'has_hole', 'has_stairs','floor','is_blank'])
# Define Tile properties; replace with exact properties from the document
TILE_PROPERTIES = {
    'A': Tile('A', [1,3], [], False, False,1,False),
    'B': Tile('B', [3], [1],True,True,0,False),
    'C': Tile('C', [], [2,3], True, False,0,False),
    'D': Tile('D', [1,2], [], False, False,1,False),
    'E': Tile('E', [],[],False,False,0,True), # O blank tile
    'F': Tile('F', [], [0,3], True, False,0,False),
    'G': Tile('G', [0,1], [], False, False,1,False),
    'H': Tile('H', [3], [1],True,True,0,False),
    'I': Tile('I', [], [2,3], True, False,0,False)
}

# in the following pairs i have (side1,side2,differece in positions that is allowed) 
side_pairs_allowed = [(0,2,3),(2,0,-3),(1,3,-1),(3,1,1)]

class State:
    
    def __init__(self, board, pawn_pos):
        self.board = board
        self.pawn_pos = pawn_pos
        self.blank_pos = None
        x = copy.copy(self.board)
        x.append(self.pawn_pos)
        self.net_tuple = tuple(x)
        for i in range(9):
            if(TILE_PROPERTIES[self.board[i]].is_blank):
                self.blank_pos = i
                break

    def __hash__(self):
        return hash(self.net_tuple)

    def __eq__(self, other):
        return self.net_tuple==other.net_tuple
    
    def __lt__(self,other):
        return self.net_tuple<other.net_tuple

    def is_connected(self,t1, t2):
        tile1 = TILE_PROPERTIES[self.board[t1]]
        if t2==-1:
            if t1==0 and 3 in tile1.top_open:
                return True,(3,1)
            else:
                return False,None
        tile2 = TILE_PROPERTIES[self.board[t2]]

        for s1 in tile1.top_open:
            for s2 in tile2.top_open:
                if(s1,s2,t1-t2) in side_pairs_allowed:
                    return True,(s1,s2)
                
        for s1 in tile1.ground_open:
            for s2 in tile2.ground_open:
                if(s1,s2,t1-t2) in side_pairs_allowed:
                    return True,(s1,s2)
    
        return False,None
    
    def copy(self):
        return State(list(self.board), self.pawn_pos)
    
    def heuristic(self):
        if self.pawn_pos==-1:
            return 0
        x,y = self.pawn_pos//3,self.pawn_pos%3
        heu = abs(x)+abs(y)+1
        if self.blank_pos==0:
            heu+=1
        top = TILE_PROPERTIES[self.board[0]]
        if not top.is_blank and (top.floor==0 or 3 not in top.top_open):
            x_blank,y_blank = self.blank_pos//3,self.blank_pos%3
            heu+=x_blank+y_blank+1
        tile = TILE_PROPERTIES[self.board[self.pawn_pos]]
        if 0 not in tile.top_open and 3 not in tile.top_open and 0 not in tile.ground_open and 3 not in tile.ground_open:
            heu+=2
        return heu



def get_neighbouring_states(state:State):
    states = []
    blank_pos = state.blank_pos
    up = blank_pos-3
    down = blank_pos+3
    right = blank_pos+1
    left = blank_pos-1
    blank_tile_name = TILE_PROPERTIES[state.board[blank_pos]].name
    if up>=0 and up!=state.pawn_pos:
        new_board = copy.copy(state.board)
        new_board[blank_pos],new_board[up] = new_board[up],new_board[blank_pos]
        states.append((State(new_board,state.pawn_pos),1,[f"move blank up"]))
    if down<9 and down!=state.pawn_pos:
        new_board = copy.copy(state.board)
        new_board[blank_pos],new_board[down] = new_board[down],new_board[blank_pos]
        states.append((State(new_board,state.pawn_pos),1,[f"move blank down"]))
    if right<9 and right//3 == blank_pos//3 and right!=state.pawn_pos:
        # to ensure right is in same row as blank pos
        new_board = copy.copy(state.board)
        new_board[blank_pos],new_board[right] = new_board[right],new_board[blank_pos]
        states.append((State(new_board,state.pawn_pos),1,[f"move blank right"]))
    if left>=0 and left//3 == blank_pos//3 and left!=state.pawn_pos:
        # to ensure left is in same row as blank pos
        new_board = copy.copy(state.board)
        new_board[blank_pos],new_board[left] = new_board[left],new_board[blank_pos]
        states.append((State(new_board,state.pawn_pos),1,[f"move blank left"]))
    
    #checking for new pawn positions
    current_tile_pos = state.pawn_pos
    current_tile = TILE_PROPERTIES[state.board[current_tile_pos]]
    if not current_tile.has_stairs:
        new_tile_possible_positions = [current_tile_pos+1,current_tile_pos-1,current_tile_pos+3,current_tile_pos-3]
        directions = ["right","left","down","up"]
        for new_tile_position,direction in zip(new_tile_possible_positions,directions):
            if new_tile_position<9 and new_tile_position>=0:
                if abs(new_tile_position - current_tile_pos)==1 and current_tile_pos//3!=new_tile_position//3:
                    continue
                connec,sides = state.is_connected(current_tile_pos,new_tile_position)
                new_tile = TILE_PROPERTIES[state.board[new_tile_position]]
                if connec and new_tile.has_hole:
                    states.append((State(state.board,new_tile_position),1,[f"move {direction}"]))
    else:
        new_tile_possible_positions = [current_tile_pos+1,current_tile_pos-1,current_tile_pos+3,current_tile_pos-3]
        directions = ["right","left","down","up"]
        for new_tile_position ,direction in zip(new_tile_possible_positions,directions):
            if new_tile_position<9 and new_tile_position>=-1:
                if abs(new_tile_position - current_tile_pos)==1 and current_tile_pos//3!=abs(new_tile_position)//3:
                    continue
                connec,sides = state.is_connected(current_tile_pos,new_tile_position)
                if connec and new_tile_position==-1:
                    states.append((State(copy.copy(state.board),new_tile_position),1,[f"move {direction}"]))
                    continue
                new_tile = TILE_PROPERTIES[state.board[new_tile_position]]
                if connec and new_tile.has_hole:
                    states.append((State(copy.copy(state.board),new_tile_position),1,[f"move {direction}"]))
                elif connec and not new_tile.has_hole:
                    # stairs check for connection
                    cur_tile = new_tile
                    cur_pos = new_tile_position
                    last_side = sides[1]
                    path_cost = 1
                    path = []
                    path.append(f"move {direction}")
                    while (not cur_tile.has_hole) and cur_pos!=-1:
                        next_side = None
                        new_tile_pos = None
                        for side in cur_tile.top_open:
                            if side==last_side:
                                continue
                            if side==0:
                                new_tile_pos = cur_pos-3
                                if new_tile_pos>=-1 and new_tile_pos<9:
                                    next_side = 2
                                    direction = "up"
                                    break
                            elif side ==1:
                                new_tile_pos = cur_pos+1
                                if new_tile_pos>=-1 and new_tile_pos<9 and (abs(new_tile_pos)//3)==(cur_pos//3):
                                    next_side = 3
                                    direction = "right"
                                    break
                            elif side==2:
                                new_tile_pos = cur_pos+3
                                if new_tile_pos>=-1 and new_tile_pos<9:
                                    next_side = 0
                                    direction = "down"
                                    break
                            else:
                                new_tile_pos = cur_pos-1
                                if new_tile_pos>=-1 and new_tile_pos<9 and (abs(new_tile_pos)//3)==(cur_pos//3):
                                    next_side = 1
                                    direction = "left"
                                    break
                        
                        if next_side==None:
                            break
                        if state.is_connected(cur_pos,new_tile_pos)[0]:
                            if new_tile_pos!=-1:
                                cur_tile = TILE_PROPERTIES[state.board[new_tile_pos]]
                            cur_pos = new_tile_pos
                            last_side = next_side
                            path_cost+=1
                            path.append(f"move {direction}")
                        else:
                            break
                    if cur_tile.has_hole or cur_pos==-1:
                        states.append((State(copy.copy(state.board),cur_pos),path_cost,path))
    return states

def check_goal_state(state):
    if state.pawn_pos==-1:
        return True
    return False

def A_star(start_state):
    heap = []
    visited = set()
    costs = dict()
    par = dict()
    par[start_state] = (start_state,None)
    st = State(list(start_state[0]),start_state[1])
    heapq.heappush(heap, (st.heuristic(),0, start_state)) # (cost, state)
    costs[start_state] = 0
    
    while len(heap)>0:
        heu,cur_cost, cur_state = heapq.heappop(heap)
        state = State(list(cur_state[0]),cur_state[1])
        if cur_state in visited:
            continue
        visited.add(cur_state)
        if check_goal_state(state):
            return cur_cost,cur_state,par
        for next_state, trans_cost,moves in get_neighbouring_states(state):
            next_state_tup = (tuple(next_state.board),next_state.pawn_pos)
            new_cost = cur_cost + trans_cost
            if (next_state_tup not in visited) or new_cost+next_state.heuristic()< costs[next_state_tup]:
                costs[next_state_tup] = new_cost+next_state.heuristic()
                par[next_state_tup] = (cur_state,moves)
                heapq.heappush(heap, (new_cost+next_state.heuristic(),new_cost, next_state_tup))
    return -1


print("""       Board Shape
        [A,B,C   
        D,E,F   
        G,H,I]  
""")
Tiles = ['A','B','C','D','E','F','G','H','I']
pawn_pos = 8
for t in Tiles:
    print("For tile ",t)
    s = input("Enter top open sides separated with ',' (just skip if none): ")
    s = s.strip()
    s = s.split(',')
    top_sides = []
    if len(s)>0 and s[0]!='':
        top_sides = [int(i.strip()) for i in s]
    ground_sides = []
    if len(top_sides)<2:
        s = input("Enter ground open sides separated with ',' (just skip if none): ")
        s = s.strip()
        s = s.split(',')
        if len(s)>0 and s[0]!='':
            ground_sides = [int(i.strip()) for i in s]
    has_hole = False
    floor = 0
    if len(top_sides)==2:
        floor = 1
    if(len(ground_sides)>0):
        has_hole = True
    has_stairs = False
    if(len(ground_sides)==1):
        has_stairs=True
    is_blank = False
    s = input("Enter if it is blank Tile or not (Y or N): ")
    s = s.strip().lower()
    if s=='y':
        is_blank = True
    TILE_PROPERTIES[t] = Tile(t,top_sides,ground_sides,has_hole,has_stairs,floor,is_blank)
    print()
    print()

s = input("Enter pawn pos a single integer (0-8): ")
s = s.strip()
pawn_pos = int(s[0])
start = (('A','B','C','D','E','F','G','H','I'), pawn_pos)
v = A_star(start)
if v==-1:
    print("Not Possible")
else:
    print("Len",v[0])
    path_comp = []
    par = v[2]
    state = v[1]
    path = []
    while(par[state][0]!=state):
        path_comp.append(par[state][1])
        state = par[state][0]
    for i in range(len(path_comp)-1,-1,-1):
        path.extend(path_comp[i])
    for i in range(len(path)-1):
        print(path[i],end=" . ")
    print(path[-1])
