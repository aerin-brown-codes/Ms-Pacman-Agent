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

            # Develop State
            center_x = int(ram[10])
            center_y = int(ram[16])

            new_state = ""

            ghosts = [
                (int(ram[6]), int(ram[12]), int(ram[1])),
                (int(ram[7]), int(ram[13]), int(ram[2])),
                (int(ram[8]), int(ram[14]), int(ram[3])),
                (int(ram[9]), int(ram[15]), int(ram[4]))
            ]   
            ghost_vectors = []
            for ghost in ghosts:
                ghost_vectors.append([center_x - ghost[0], center_y - ghost[1], ghost[2]])
            ghost_vectors.sort(key = lambda g: (g[0] ** 2 + g[1] **2) ** 0.5)
            new_state = " ".join([",".join([str(i) for i in g]) for g in ghost_vectors])

            fruit = (int(ram[11]) - center_x, int(ram[17]) - center_y, int(ram[5]))
            new_state = new_state + " " + ",".join([str(i) for i in fruit])

            # Find nearest pellet and get vector
            queue = [(center_x, center_y)]
            visited = [(center_x, center_y)]
            while len(queue) > 0:
                item = queue.pop(0)
                color = screen[item[0]][item[1]]
                if pellet_arr[item[1]][item[0]] and color[0] == 228 and color[1] == 111 and color[2] == 111:
                    new_state = new_state + " " + str(item[0]) + str(item[1])
                    break
                if item[0] + 1 < len(screen) and (item[0] + 1, item[1]) not in visited:
                    queue.append((item[0] + 1, item[1]))
                    visited.append((item[0] + 1, item[1]))
                if item[0] - 1 >= 0 and (item[0] - 1, item[1]) not in visited:
                    queue.append((item[0] - 1, item[1]))
                    visited.append((item[0] - 1, item[1]))
                if item[1] + 1 < len(screen[0]) and (item[0], item[1] + 1) not in visited:
                    queue.append((item[0], item[1] + 1))
                    visited.append((item[0], item[1] + 1))
                if item[1] - 1 >= 0 and (item[0], item[1] - 1) not in visited:
                    queue.append((item[0], item[1] - 1))
                    visited.append((item[0], item[1] - 1))
            
            # Check if adjacent spots are free
            x = center_x
            while x > 0:
                color = screen[x][center_y]
                if color[0] == 228 and color[1] == 111 and color[2] == 111:
                    new_state = new_state + " 0"
                    break
                elif color[0] == 0 and color[1] == 28 and color[2] == 136:
                    new_state = new_state + " 1"
                    break
                x -= 1
            x = center_x
            while x < len(screen):
                color = screen[x][center_y]
                if color[0] == 228 and color[1] == 111 and color[2] == 111:
                    new_state = new_state + " 0"
                    break
                elif color[0] == 0 and color[1] == 28 and color[2] == 136:
                    new_state = new_state + " 1"
                    break
                x += 1
            y = center_y
            while y > 0:
                color = screen[center_x][y]
                if color[0] == 228 and color[1] == 111 and color[2] == 111:
                    new_state = new_state + " 0"
                    break
                elif color[0] == 0 and color[1] == 28 and color[2] == 136:
                    new_state = new_state + " 1"
                    break
                y -= 1
            y = center_y
            while y < len(screen[center_x]):
                color = screen[center_x][y]
                if color[0] == 228 and color[1] == 111 and color[2] == 111:
                    new_state = new_state + " 0"
                    break
                elif color[0] == 0 and color[1] == 28 and color[2] == 136:
                    new_state = new_state + " 1"
                    break
                y += 1


            if display:
                surface = pygame.surfarray.make_surface(screen)

            a = hf.q_learning_agent(new_state, reward, q, n, old_state, a, 0.01, 0.99, legal_actions)
            reward = ale.act(a)
            total_reward += reward

            if display:
                window.blit(surface, (0, 0))
                pygame.display.update()
                time.sleep(0.01)
    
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
        with open('agent3_q', 'rb') as f:
            q = pickle.load(f)
        with open('agent3_n', 'rb') as f:
            n = pickle.load(f)

    with open('pellet_arr', 'rb') as f:
        pellet_arr = pickle.load(f)
    
    print(len(pellet_arr))
    print(len(pellet_arr[0]))

    main(bin_file, num_games, display)

    if write_new_values:
        with open('agent3_q', 'wb') as f:
            pickle.dump(q, f)
        with open('agent3_n', 'wb') as f:
            pickle.dump(q, f)