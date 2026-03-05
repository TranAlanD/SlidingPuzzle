import sys
import random
from collections import deque
import heapq
import time

class BrickPuzzle:

    def __init__(self):
        self.board = []
        self.boardHeight = 0
        self.boardWidth = 0


    def load_game_state(self, filename):
        self.board = []
        try:
            with open(filename, "r") as file:
                lines = file.readlines()                            # get the board
        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")           # CHECK we have the file
            sys.exit(1)

        for line in lines:                    
            cleanLine = [int(x) for x in line.strip().rstrip(",").split(",")] # get all board values
            self.board.append(cleanLine)
            
        if (len(self.board) < 1 or len(self.board[0]) != 2): # CHECK we have the board dimensions
            print(f"Error: Board header invalid '{filename}'")
            sys.exit(1)

        self.boardWidth = self.board[0][0]
        self.boardHeight = self.board[0][1]

        if (len(self.board) != self.boardHeight + 1):        # CHECK board dimension correct
            print("Error: Board height mismatch '{filename}'")
            sys.exit(1)

        for width in self.board[1:]:
            if (len(width) != self.boardWidth):
                print("Error: Board width mismatch '{filename}'")
                sys.exit(1)




    def printBoard(self, board=None):
        if (board == None):
            board = self.board
        print(f"{board[0][0]},{board[0][1]},")

        for height in range(1, board[0][1] + 1):        # from 1 (skipping board size) to end +1 since we skip first
            for width in range(0, board[0][0]):         # from 0 to width
                print(f"{board[height][width]:>2}", end=",")
            print()


    def cloneBoard(self):                                        # Takes all the values in board an copies them over to a new board
        cloneBoard = BrickPuzzle.__new__(BrickPuzzle)

        cloneBoard.board = [row[:] for row in self.board]
        cloneBoard.boardHeight = self.boardHeight
        cloneBoard.boardWidth = self.boardWidth

        return cloneBoard
    

    def boardDone(self):
        for height in range(1, self.boardHeight + 1):       
            for width in range(0, self.boardWidth):        
                if(self.board[height][width] == -1):
                    return False
        return True
    

    def availableMoves(self):
        allPieces = self.findAllPieces()
        allAvailableMoves = self.createMoveList(allPieces)

        #print(allAvailableMoves)
        for piece, move in allAvailableMoves:
            print(f'({piece}, {move})')




    def findAllPieces(self, board=None):                        # find all pieces that we MIGHT be able to move
        cloneBoard = self if board == None else board

        allPieces = {}

        for height in range(1, cloneBoard.boardHeight + 1):       
            for width in range(0, cloneBoard.boardWidth): 

                if (cloneBoard.board[height][width] in (-1, 0, 1)):      # don't include walls/empty tiles/ winning tiles
                    continue

                if (cloneBoard.board[height][width] not in allPieces):            # add piece
                    allPieces[cloneBoard.board[height][width]] = []          
                allPieces[cloneBoard.board[height][width]].append((height,width)) # add piece coords

        #print(allPieces)
        return allPieces


    def createMoveList(self, allPieceCoords, board=None):    
        cloneBoard = self if board == None else board

        moves = []

        for piece, coords in allPieceCoords.items():
            moves.extend(cloneBoard.checkSurroundingPieces(coords, piece, board))

        #print(moves)
        return moves
        

    def checkSurroundingPieces(self, coords, piece, board=None): # use piece and type of block to determine moves
        cloneBoard = self if board == None else board

        moveList = []
        directions = [("down", 1, 0), ("up", -1, 0), ("left", 0, -1), ("right", 0, 1)] # up, down, left, right
        
        for dir, dy, dx in directions:
            allPiecesCanMove = True

            for pieceHeight, pieceWidth in coords:   # test if all pieces can move in the direction either 0 or itself

                height = pieceHeight + dy
                width = pieceWidth + dx

                if not (1 <= height <= cloneBoard.boardHeight and
                        0 <= width < cloneBoard.boardWidth):
                    allPiecesCanMove = False
                    break

                if (piece == 2 and
                    cloneBoard.board[height][width]) not in (0, -1, piece):
                    allPiecesCanMove = False
                    break

                elif(piece != 2 and 
                    cloneBoard.board[height][width]) not in (0, piece):
                    allPiecesCanMove = False
                    break
                
            if (allPiecesCanMove == True):
                moveList.append((piece, dir))

        #print(moveList)
        return moveList
    

    def applyMove(self, move, board=None):
        cloneBoard = self if board == None else board
            
        allPieces = cloneBoard.findAllPieces(board)
        availableMovesList = cloneBoard.createMoveList(allPieces) # create list of available moves

        try:                                                # CHECK move is allowed
            playerMove = move.strip("()").split(",")        

            if (len(playerMove) != 2):
                raise ValueError
            
            if (playerMove[1] not in ("up", "down", "left", "right")):
                raise ValueError
            
            playerPiece = int(playerMove[0])
            pieceDir = playerMove[1]
        except ValueError:
            print(f"Error: Move format invalid '{move}' should be '(piece,direction)'")
            sys.exit(1)


        if ((playerPiece,pieceDir) not in availableMovesList):
            print(f"Error: Move '({playerPiece},{pieceDir})' not in available move list")
            print(availableMovesList)
            sys.exit(1)

        for piece, dir in availableMovesList:
            if (piece == playerPiece and dir == pieceDir):

                if dir == "down":       # flip height and width to deal with down and right
                    heightRange = range(cloneBoard.boardHeight, 0, -1)  
                    widthRange = range(0, cloneBoard.boardWidth)
                elif dir == "right":
                    heightRange = range(1, cloneBoard.boardHeight + 1)
                    widthRange = range(cloneBoard.boardWidth - 1, -1, -1)  
                else:                   # up or left
                    heightRange = range(1, cloneBoard.boardHeight + 1)
                    widthRange = range(0, cloneBoard.boardWidth)

                for height in heightRange:       
                    for width in widthRange: 
                        if (cloneBoard.board[height][width] == piece): 
                            if (dir == "down"):
                                #print("applied down")
                                cloneBoard.board[height][width] = 0
                                cloneBoard.board[height + 1][width] = piece
                            elif (dir == "up"):
                                #print("applied up")
                                cloneBoard.board[height][width] = 0
                                cloneBoard.board[height - 1][width] = piece
                            elif (dir == "left"):
                                #print("applied left")
                                cloneBoard.board[height][width] = 0
                                cloneBoard.board[height][width - 1] = piece
                            elif (dir == "right"):
                                #print("applied right")
                                cloneBoard.board[height][width] = 0
                                cloneBoard.board[height][width + 1] = piece
        #print("Clone board:")
        #cloneBoard.printBoard()
        return cloneBoard.board

    @staticmethod
    def compare(gameBoard, gameBoard2):
        if (gameBoard.boardHeight != gameBoard2.boardHeight or gameBoard.boardWidth != gameBoard2.boardWidth):
            return False
        
        for height in range(1, gameBoard.boardHeight + 1):       
            for width in range(0, gameBoard.boardWidth): 
                if (gameBoard.board[height][width] != gameBoard2.board[height][width]):
                    return False
        return True


    def normalize(self): # shout out prof for the algorithm
        cloneBoard = self.cloneBoard()
        nextIdx = 3

        for height in range(1, cloneBoard.boardHeight + 1):       
            for width in range(0, cloneBoard.boardWidth): 
                if (cloneBoard.board[height][width] == nextIdx):
                    nextIdx = nextIdx + 1
                elif (cloneBoard.board[height][width] > nextIdx):
                    cloneBoard.swapIdx(nextIdx, cloneBoard.board[height][width], cloneBoard)
                    nextIdx = nextIdx + 1

        #cloneBoard.board = cloneBoard.board
        return cloneBoard.board


    def swapIdx(self, idx1, idx2, cloneBoard): 
        for height in range(1, cloneBoard.boardHeight + 1):       
            for width in range(0, cloneBoard.boardWidth): 
                if (cloneBoard.board[height][width] == idx1):
                    #print("swapped " + str(height) + " " + str(width) + "with " + str(idx1))
                    cloneBoard.board[height][width] = idx2
                elif (cloneBoard.board[height][width] == idx2):  
                    #print("swapped " + str(height) + " " + str(width) + "with " + str(idx2))
                    cloneBoard.board[height][width] = idx1
        return cloneBoard.board


    def randomWalks(self, numMoves):
        self.printBoard()                           # show original board

        allPieces = self.findAllPieces()
        allAvailableMoves = self.createMoveList(allPieces)
        randomLengthGen = len(allAvailableMoves)    # randrange (start, stop - 1)

        #print(allPieces)
        #print(allAvailableMoves)
        #print(randomLengthGen)

        if (randomLengthGen > 0):
            while (numMoves != 0):
                chosenMove = random.randrange(0, randomLengthGen)
                #print(chosenMove)   

                move = allAvailableMoves[chosenMove] # formating
                print()
                print(f"({move[0]}, {move[1]})")

                self.board = self.applyMove(f"({move[0]},{move[1]})")     

                self.board = self.normalize()

                self.printBoard()

                if (self.boardDone() == True):
                    break
                else:
                    allPieces = self.findAllPieces()     # remake available moves list
                    allAvailableMoves = self.createMoveList(allPieces)
                    randomLengthGen = len(allAvailableMoves)    
                
                numMoves = int(numMoves) - 1

# ===
    def createKey(self, board):
        return tuple(map(tuple, board.board))

    def bfs(self, board):
        startTime = time.time()

        startKey = self.createKey(board)
        nodesVisited = 0
        movesToSolvePuzzle = []

        closedList = set()
        openList = set()
        queue = deque()
        listOfMoves = {}

        queue.append(board)

        while queue:
            board = queue.popleft()
            #board.printBoard()

            curKey = self.createKey(board)

            openList.discard(curKey)
            closedList.add(curKey)

            if board.boardDone():
                movesToSolvePuzzle = []
                key = self.createKey(board)

                while key != startKey:
                    parentKey, keyMove = listOfMoves[key]
                    movesToSolvePuzzle.append(keyMove)
                    key = parentKey

                movesToSolvePuzzle.reverse()

                return (
                    movesToSolvePuzzle,
                    board,
                    nodesVisited,
                    time.time() - startTime,
                    len(movesToSolvePuzzle)
                )

            allPieces = board.findAllPieces()
            availableMovesList = board.createMoveList(allPieces)
            #print(f"Available moves: {availableMovesList}")

            for move in availableMovesList: 
                newBoard = board.cloneBoard()                                           # Make a new board
                newBoard.board = newBoard.applyMove(f"({move[0]},{move[1]})", newBoard) # Apply move to new board
                newBoard.board = newBoard.normalize()                                   # normalize board

                newKey = self.createKey(newBoard)

                # print(move)
                if newKey in closedList or newKey in openList:
                    continue

                nodesVisited = nodesVisited + 1       # add to number of moves every move in open list
                openList.add(newKey)
                queue.append(newBoard)                                 
                listOfMoves[newKey] = curKey, move

    def dfs(self, board, useLists, maxDepth=None):
        startTime = time.time()

        startKey = self.createKey(board)
        depth = 0
        nodesVisited = 0

        listOfMoves = {}
        listOfMoves[startKey] = (None, None)

        if useLists:
            closedList = set()
            openList = set()
        else:
            depthNodesList = {}

        stack = deque()
        stack.append((board, depth))


        while stack:
            board, depth = stack.pop()
            nodesVisited = nodesVisited + 1               

            curKey = self.createKey(board)

            if useLists:
                openList.discard(curKey)
                closedList.add(curKey)
            else:
                depthNodesList[curKey] = depth

            if board.boardDone():
                movesToSolvePuzzle = []
                key = self.createKey(board)

                while key != startKey:
                    parentKey, keyMove = listOfMoves[key]
                    movesToSolvePuzzle.append(keyMove)
                    key = parentKey

                movesToSolvePuzzle.reverse()

                return (
                    movesToSolvePuzzle,
                    board,
                    nodesVisited,
                    time.time() - startTime,
                    len(movesToSolvePuzzle)
                )

            if maxDepth is not None and depth >= maxDepth: 
                continue

            allPieces = board.findAllPieces()
            availableMovesList = board.createMoveList(allPieces)
            #print(f"Available moves: {availableMovesList}")

            newDepth = depth + 1
            for move in availableMovesList: 
                newBoard = board.cloneBoard()                                           # Make a new board
                newBoard.board = newBoard.applyMove(f"({move[0]},{move[1]})", newBoard) # Apply move to new board
                newBoard.board = newBoard.normalize()                                   # normalize board
                #board.printBoard()
                #newBoard.printBoard()

                newKey = self.createKey(newBoard)

                # print(move)
                if useLists:
                    if (newKey in closedList or newKey in openList):
                        continue
                    openList.add(newKey)
                    listOfMoves[newKey] = curKey, move      # newKey parent is curKey
                    stack.append((newBoard, newDepth))   


                if not useLists:
                    if newKey not in depthNodesList:
                        depthNodesList[newKey] = newDepth
                        listOfMoves[newKey] = curKey, move
                        stack.append((newBoard, newDepth))
                        continue

                    elif newDepth < depthNodesList[newKey]:
                        depthNodesList[newKey] = newDepth
                        listOfMoves[newKey] = curKey, move
                        stack.append((newBoard, newDepth))
                        continue
                    continue

        return None

    def ids(self, board):
        startTime = time.time()
        maxDepth = 0

        while True:
            result = self.dfs(board, False, maxDepth)

            if result is not None:
                moves, finalBoard, nodes, dfsTime, length = result # dont use time, we dont want the dfs time

                endTime = time.time()
                totalTime = endTime - startTime
                # print moves
                for piece, direction in moves:
                    print(f"({piece},{direction})")

                print()
                finalBoard.printBoard()
                print()
                print(nodes)
                print(f"{totalTime:.2f}")
                print(length)
                return

            maxDepth += 1


    def heuristic(self, board): # manhattan distance
        listOfDistances = []
        startAndEndPieces = {}
        startAndEndPieces[-1] = []
        startAndEndPieces[2] = []

        for height in range(1, board.boardHeight + 1):       
            for width in range(0, board.boardWidth):  
                if board.board[height][width] == -1:
                    startAndEndPieces[-1].append((height, width))
                if board.board[height][width] == 2:
                    startAndEndPieces[2].append((height, width))
        #print(startAndEndPieces)
        
        for x1, y1 in startAndEndPieces[-1]:
            for x2, y2 in startAndEndPieces[2]:
                distance = abs(x1 - x2) + abs(y1 - y2)
                listOfDistances.append(distance)

        if not listOfDistances:
            return 0

        smallest = listOfDistances[0]

        for distance in listOfDistances:
            if distance < smallest:
                smallest = distance
        #print(smallest)
        return smallest


    def astar(self, board):
        startTime = time.time()

        startKey = self.createKey(board)
        movesSoFar = {startKey: 0} # This is my cost search, num moves to get to this board
        nodesVisited = 0
        numberOfMovesNeeded = 0

        listOfMoves = {}
        listOfMoves[startKey] = (None, None)

        closedList = set()
        openList = set()
        priorityQueue = []
        tie = 0

        heapq.heappush(priorityQueue, (self.heuristic(board), tie, board))

        while priorityQueue:
            board = heapq.heappop(priorityQueue)[2]
            nodesVisited = nodesVisited + 1               

            curKey = self.createKey(board)

            openList.discard(curKey)
            closedList.add(curKey)

            if board.boardDone():
                movesToSolvePuzzle = []
                key = self.createKey(board)

                while key != startKey:
                    parentKey, keyMove = listOfMoves[key]
                    movesToSolvePuzzle.append(keyMove)
                    key = parentKey

                movesToSolvePuzzle.reverse()

                return (
                    movesToSolvePuzzle,
                    board,
                    nodesVisited,
                    time.time() - startTime,
                    len(movesToSolvePuzzle)
                )

            allPieces = board.findAllPieces()
            availableMovesList = board.createMoveList(allPieces)
            #print(f"Available moves: {availableMovesList}")

            for move in availableMovesList: 
                newBoard = board.cloneBoard()                                           # Make a new board
                newBoard.board = newBoard.applyMove(f"({move[0]},{move[1]})", newBoard) # Apply move to new board
                newBoard.board = newBoard.normalize()                                   # normalize board
                #board.printBoard()
                #newBoard.printBoard()

                newKey = self.createKey(newBoard)

                if newKey in closedList or newKey in openList:
                    continue

                cost = movesSoFar[curKey] + 1

                if cost not in movesSoFar:
                    movesSoFar[newKey] = cost

                f = cost + self.heuristic(newBoard)

                openList.add(newKey)
                tie = tie + 1
                heapq.heappush(priorityQueue, (f, tie, newBoard))                                
                listOfMoves[newKey] = curKey, move      # newKey parent is curKey


def main():
#==set up arguments

    numOfCommands = len(sys.argv)       # arg[0] sbp.py

    if (numOfCommands < 2):
        print("Error: Not enough command arguments")
        sys.exit(1)

    command = sys.argv[1]               # command argv[1]
    if (numOfCommands >= 3):
        optionalArg1 = sys.argv[2]      # optional argument #1 argv[2]
    if (numOfCommands >= 4):
        optionalArg2 = sys.argv[3]      # optional argument #1 argv[3]


    gameBoard = BrickPuzzle()
#==


    if command not in ["print", "done", "availableMoves", "applyMove", "compare", "norm", "random", "bfs", "dfs", "ids", "astar"]:
        print("Error: Not a valid command")
        sys.exit(1)

    gameBoard.load_game_state(optionalArg1)
    
    if (numOfCommands >= 3):
        if (command == 'print'):    #print needs a <command> |<.txt file>|
            gameBoard.printBoard()


        elif (command == 'done'):
            if (gameBoard.boardDone() == True):
                print("True")
            else:
                print("False")


        elif (command == 'availableMoves'):
            gameBoard.availableMoves()

        
        elif (command == 'norm'):
            board = gameBoard.normalize()
            gameBoard.printBoard(board)

        elif command == 'bfs':
            moves, finalBoard, nodes, elapsed, length = gameBoard.bfs(gameBoard)

            # print moves
            for piece, direction in moves:
                print(f"({piece},{direction})")

            print()
            finalBoard.printBoard()
            print()
            print(nodes)
            print(f"{elapsed:.2f}")
            print(length)

        elif (command == 'dfs'):
            moves, finalBoard, nodes, elapsed, length = gameBoard.dfs(gameBoard, True)

            # print moves
            for piece, direction in moves:
                print(f"({piece},{direction})")

            print()
            finalBoard.printBoard()
            print()
            print(nodes)
            print(f"{elapsed:.2f}")
            print(length)

        elif (command == 'ids'):
            gameBoard.ids(gameBoard)

        elif (command == 'astar'):
            moves, finalBoard, nodes, elapsed, length = gameBoard.astar(gameBoard)

            # print moves
            for piece, direction in moves:
                print(f"({piece},{direction})")

            print()
            finalBoard.printBoard()
            print()
            print(nodes)
            print(f"{elapsed:.2f}")
            print(length)

    if (numOfCommands >= 4):
        if (command == 'applyMove'):
            board = gameBoard.applyMove(optionalArg2)
            gameBoard.printBoard(board)

        
        if (command == 'compare'):
            gameBoard2 = BrickPuzzle()
            gameBoard2.load_game_state(optionalArg2)
            if (gameBoard.compare(gameBoard, gameBoard2) == True):
                print("True")
            else:
                print("False")

        if (command == 'random'):
            gameBoard.randomWalks(optionalArg2)



if __name__ == "__main__":
    main()


