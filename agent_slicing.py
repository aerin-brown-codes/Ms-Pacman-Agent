import sys
from random import randrange
from ale_py import ALEInterface
import pygame
import time
import pickle
import helperFunctions as hf

q = {}
n = {}
pellet_arr = []
    
def main(bin_file, num_games, display):
    ale = ALEInterface()
    ale.setInt('random_seed', 123)
    ale.loadROM(bin_file)
    if display:
        pygame.init()
        width = 210
        height = 160
        window = pygame.display.set_mode((width, height))
    best_score = 0
    total_score = 0
        
    # Get the list of legal actions
    legal_actions = ale.getMinimalActionSet()

    new_state = None
    old_state = None
    reward = 0
    a = None

    avg_denominator = num_games

    while num_games > 0:
        total_reward = 0
        while not ale.game_over():
            screen = ale.getScreenRGB()
            ram = ale.getRAM()

            center_x = int(ram[10])
            center_y = int(ram[16])

            old_state = new_state
            new_state = ""

            for x in range(center_x - 20, center_x + 20, 3):
                if x >= 0 and (x + 3) < len(screen):
                    for y in range(center_y - 20, center_y + 20, 3):
                        if y >= 0 and (y + 3) < len(screen[0]):
                            colors = {}
                            max_color = None
                            max_color_n = 1
                            has_pellet = False
                            for i in range(x, x + 3):
                                for j in range(y, y + 3):
                                    key = "".join([str(i) for i in screen[x][y]])
                                    if key not in colors.keys():
                                        colors[key] = 1
                                        if not max_color:
                                            max_color = key
                                    else:
                                        colors[key] += 1
                                        if colors[key] > max_color_n:
                                            max_color_n = colors[key]
                                            max_color = key
                                    try:
                                        if pellet_arr[y][x] and key == "228111111":
                                            has_pellet = True
                                    except:
                                        print("X: " + str(x))
                                        print("Y: " + str(y))
                                        print("PELLET ARR: " + str(len(pellet_arr)) + " x " + str(len(pellet_arr[0])))
                                        print("SCREEN: " + str(len(screen)) + " x " + str(len(screen[0])))
                                        raise IndexError
                            if has_pellet and (key == "228111111" or key == "028136"):
                                max_color = "255255255"
                            new_state = new_state + " " + max_color

            if display:
                surface = pygame.surfarray.make_surface(screen)

            a = hf.q_learning_agent(new_state, reward, q, n, old_state, a, 0.01, 0.99, legal_actions)
            try:
                reward = ale.act(a)
            except:
                print(a)
                print(type(a))
                raise TypeError
            total_reward += reward

            if display:
                window.blit(surface, (0, 0))
                pygame.display.update()
                #time.sleep(0.01)
    
        print(f'Episode ended with score: {total_reward}')
        num_games -= 1
        best_score = max(best_score, total_reward)
        total_score += total_reward
        if num_games != 0:
            ale.reset_game()
    
    print("Best score: " + str(best_score))
    print("Average score: " + str(total_score / avg_denominator))
    pygame.quit()

if __name__ == '__main__':
    if len(sys.argv) < 2:
      print(f"Usage: {sys.argv[0]} bin_file (num_games) (display) (load_old_values) (write_new_values)")
      sys.exit()

    bin_file = sys.argv[1]
    if len(sys.argv) >= 6:
        num_games = int(sys.argv[2])
        display = sys.argv[3] == "True"
        learn_from_old_values = sys.argv[4] == "True"
        write_new_values = sys.argv[5] == "True"
    else:
        num_games = 1
        display = False
        learn_from_old_values = True
        write_new_values = True

    if learn_from_old_values:
        with open('agent2_q', 'rb') as f:
            q = pickle.load(f)
        with open('agent2_n', 'rb') as f:
            n = pickle.load(f)

    with open('pellet_arr', 'rb') as f:
        pellet_arr = pickle.load(f)
    
    print(len(pellet_arr))
    print(len(pellet_arr[0]))

    main(bin_file, num_games, display)

    if write_new_values:
        with open('agent2_q', 'wb') as f:
            pickle.dump(q, f)
        with open('agent2_n', 'wb') as f:
            pickle.dump(q, f)