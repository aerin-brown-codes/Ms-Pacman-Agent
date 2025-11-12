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

sector_barriers = (
    ((0, 0), (40, 40)),
    ((40, 0), (120, 30)),
    ((120, 0), (170, 40)),
    ((0, 40), (40, 120)),
    ((40, 30), (60, 135)),
    ((60, 30), (120, 135)),
    ((120, 40), (170, 120)),
    ((0, 120), (40, 159)),
    ((40, 135), (120, 159)),
    ((120, 120), (170, 159))
)
    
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
            new_state = "{center_x} {center_y}"

            # Develop State
            for (tl, br) in sector_barriers:
                fruit_color = None
                has_pellet = False
                done = False
                for x in range(tl[0], br[0]):
                    for y in range(tl[1], br[1]):
                        color = screen[x][y]
                        if color[0] == 200 and color[1] == 72 and color[2] == 72 or \
                            color[0] == 198 and color[1] == 89 and color[2] == 179 or \
                            color[0] == 210 and color[1] == 164 and color[2] == 74 or \
                            color[0] == 184 and color[1] == 50 and color[2] == 50:
                            new_state = new_state + " " + ",".join([str(i) for i in color])
                            done = True
                            break
                        elif fruit_color == None and not ((color[0] == 228 and color[1] == 111 and color[2] == 111) \
                                  or (color[0] == 0 and color[1] == 28 and color[2] == 136) \
                                    or (color[0] == 187 and color[1] == 187 and color[2] == 53)):
                            fruit_color = color
                        elif fruit_color == None and pellet_arr[y][x] and color[0] == 228 and color[1] == 111 and color[2] == 111:
                            has_pellet == True
                    if done:
                        break
                if not done and fruit_color != None:
                    new_state = new_state + " " + ",".join([str(i) for i in fruit_color])
                elif has_pellet:
                    new_state = new_state + " 255,255,255"
                else:
                    new_state = new_state + " 0,28,136"

            if display:
                surface = pygame.surfarray.make_surface(screen)

            a = hf.q_learning_agent(new_state, reward, q, n, old_state, a, 0.01, 0.99, legal_actions)
            reward = ale.act(a)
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
        with open('agent1_q', 'rb') as f:
            q = pickle.load(f)
        with open('agent1_n', 'rb') as f:
            n = pickle.load(f)

    with open('pellet_arr', 'rb') as f:
        pellet_arr = pickle.load(f)
    
    print(len(pellet_arr))
    print(len(pellet_arr[0]))

    main(bin_file, num_games, display)

    if write_new_values:
        with open('agent1_q', 'wb') as f:
            pickle.dump(q, f)
        with open('agent1_n', 'wb') as f:
            pickle.dump(q, f)