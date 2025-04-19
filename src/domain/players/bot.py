

class Bot:
    def __init__(self, player_color):
        self.player_color = player_color
    
    def chose_origine(self, plateau):
        for i, line in enumerate(plateau):
            for j, case in enumerate(line):
                if isinstance(case, type(None)):
                    pass
                if case.color == self.player_color and len(case.check_moves(plateau, (j, i))) != 0:
                    return (j, i)
        print('no valit origine has been fond :(')

    def chose_destination(self, plateau, origine):
        moves =  plateau[7-origine[1]][origine[0]].check_moves(plateau, origine)
        print(f'these are the moves {moves}')

    def position_eval(self, plateau):
        pass