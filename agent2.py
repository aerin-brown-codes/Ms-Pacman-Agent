import sys
from random import randrange
from ale_py import ALEInterface
import pygame
import time
import pickle

q = {}
n = {}
    
def main(bin_file, num_games, display):
    ale = ALEInterface()
    ale.setInt('random_seed', 123)
    ale.loadROM(bin_file)
    if display:
        pygame.init()
        width = 210
        height = 160
        screen = pygame.display.set_mode((width, height))
    best_score = 0
        
    # Get the list of legal actions
    legal_actions = ale.getMinimalActionSet()
    num_actions = len(legal_actions)

    while num_games > 0:
        total_reward = 0
        while not ale.game_over():
            if display:
                surface = pygame.surfarray.make_surface(ale.getScreenRGB())
            a = legal_actions[randrange(num_actions)]
            #print(a)
            reward = ale.act(a)
            total_reward += reward
            if display:
                screen.blit(surface, (0, 0))
                pygame.display.update()
                time.sleep(0.01)
    
        print(f'Episode ended with score: {total_reward}')
        num_games -= 1
        best_score = max(best_score, total_reward)
    
    pygame.quit()

if __name__ == '__main__':
    if len(sys.argv) < 2:
      print(f"Usage: {sys.argv[0]} bin_file (num_games) (display) (learn_from_old_values)")
      sys.exit()

    bin_file = sys.argv[1]
    if len(sys.argv) == 5:
        num_games = int(sys.argv[2])
        display = bool(sys.argv[3])
        learn_from_old_values = bool(sys.argv[4])
    else:
        num_games = 1
        display = False
        learn_from_old_values = True

    if learn_from_old_values:
        with open('agent2_states', 'rb') as f:
            learned_values = pickle.load(f)

    main(bin_file)

    if learn_from_old_values:
        with open('agent2_states', 'wb') as f:
            pickle.dump(learned_values, f)