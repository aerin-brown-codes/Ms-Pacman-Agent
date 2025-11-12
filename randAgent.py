import sys
from random import randrange
from ale_py import ALEInterface
import pygame
import time
import numpy as np
import pickle

def main(rom_file):
    ale = ALEInterface()
    ale.setInt('random_seed', 123)
    ale.loadROM(rom_file)
    pygame.init()
    width = 210
    height = 160
    screen = pygame.display.set_mode((width, height))
    

    # Get the list of legal actions
    legal_actions = ale.getMinimalActionSet()
    num_actions = len(legal_actions)

    # colors_found = []
    # for row in ale.getScreenRGB():
    #       for pixel in row:
    #           if tuple(pixel) not in colors_found:
    #               colors_found.append(tuple(pixel))
    total_reward = 0
    while not ale.game_over():
      surface = pygame.surfarray.make_surface(ale.getScreenRGB())

      # # PELLET ARRAY
      # pellet_arr = []
      # for y in range(height):
      #   row = []
      #   for x in range(width):
      #       if x < 172:
      #         if y < 80 and y > 5:
      #           if (x + 5) % 12 <= 1 and (y) % 8 <= 3:
      #             if x < 12 and y > 39 and y < 48:
      #                row.append(False)
      #             elif x > 12 and x < 26 and ((y > 15 and y < 32) or (y > 39 and y < 48) or y > 55):
      #               row.append(False)
      #             elif x > 34 and x < 46 and (y < 15 or (y > 23 and y < 32) or (y > 39 and y < 56) or y > 63):
      #                row.append(False)
      #             elif ((x > 46 and x < 60) or (x > 84 and x < 120)) and (y > 23 and y < 32):
      #                row.append(False)
      #             elif ((x > 61 and x < 70) or (x > 80 and x < 95)) and (y < 15 or (y > 23 and y < 55) or y > 60):
      #                row.append(False)
      #             elif x > 70 and x < 84 and (y < 15 or y > 60):
      #                row.append(False)
      #             elif ((x > 110 and x < 125) or (x > 140 and x < 160)) and ((x < 125 and y < 15) or (y > 39 and y < 48) or (y > 55 and y < 63) or y > 70):
      #                row.append(False)
      #             elif x > 125 and x < 138 and ((y > 39 and y < 48) or (y > 55 and y < 63)):
      #                row.append(False)
      #             elif x > 138 and x < 150 and ((y > 15 and y < 32) or (y > 39 and y < 48) or y > 70):
      #                row.append(False)
      #             elif x > 150 and x < 160 and ((y > 15 and y < 32) or (y > 40 and y < 55)):
      #                row.append(False)
      #             else:
      #               row.append(True)
      #           else:
      #             row.append(False)
      #         elif y > 83 and y < 155:
      #           if (x + 5) % 12 <= 1 and (y + 4) % 8 <= 3:
      #             if x < 12 and y > 115 and y < 123:
      #                row.append(False)
      #             elif ((x > 110 and x < 125) or (x > 140 and x < 160)) and ((x < 125 and y > 147) or (y > 115 and y < 123) or (y > 98 and y < 107) or y < 90):
      #                row.append(False)
      #             elif x > 125 and x < 138 and ((y > 115 and y < 123) or (y > 98 and y < 107)):
      #                row.append(False)
      #             elif x > 138 and x < 150 and ((y < 147 and y > 130) or (y < 120 and y > 110) or y < 90):
      #                row.append(False)
      #             elif x > 150 and x < 160 and ((y < 147 and y > 130) or (y < 120 and y > 100)):
      #                row.append(False)
      #             elif x > 12 and x < 26 and (y < 107 or (y > 115 and y < 123) or (y > 131 and y < 147)):
      #               row.append(False)
      #             elif x > 34 and x < 46 and (y < 99 or (y > 107 and y < 123) or (y > 131 and y < 139) or y > 147):
      #                row.append(False)
      #             elif ((x > 46 and x < 60) or (x > 84 and x < 120)) and y > 131 and y < 139:
      #                row.append(False)
      #             elif ((x > 61 and x < 70) or (x > 80 and x < 95)) and (y < 99 or (y > 107 and y < 139) or y > 147):
      #                row.append(False)
      #             elif x > 70 and x < 84 and (y < 99 or y > 147):
      #                row.append(False)
      #             else:
      #               row.append(True)
      #           else:
      #             row.append(False)
      #         else:
      #            row.append(False)
      #       else:
      #           row.append(False)
      #   pellet_arr.append(row)

      # with open("pellet_arr", "wb") as f:
      #    pickle.dump(pellet_arr, f)

      pellet_surf = pygame.Surface((width, height), pygame.SRCALPHA)
      for x in range(width):
         for y in range(height):
            if x in [40, 60, 120, 170]:
               pygame.draw.rect(pellet_surf, (255, 255, 255, 255), (x, y, 1, 1))
            if y in [30, 40, 120, 135, 159]:
               pygame.draw.rect(pellet_surf, (255, 255, 255, 255), (x, y, 1, 1))

      a = legal_actions[randrange(num_actions)]
      #print(a)
      reward = ale.act(a)
      total_reward += reward
      screen.blit(surface, (0, 0))
      screen.blit(pellet_surf, (0, 0))
      pygame.display.update()
      time.sleep(10)
  
    pygame.quit()
    print(f'Episode ended with score: {total_reward}')

if __name__ == '__main__':
    if len(sys.argv) < 2:
      print(f"Usage: {sys.argv[0]} rom_file")
      sys.exit()

    rom_file = sys.argv[1]
    main(rom_file)