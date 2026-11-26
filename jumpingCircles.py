import random
import time

import pygame
import threading

class Circle:

    numOfBalls = 0

    def __init__(self):
        Circle.numOfBalls += 1
        self.color = (random.randint(0,255), random.randint(0,255), random.randint(0,255))
        self.location = (random.randint(5,screenDimensions[0]-20), random.randint(5,screenDimensions[1]-20))
        self.numJumps = random.randint(1,20)

    def jump(self):
        """
        moves circle
        :return:
        """
        for i in range(self.numJumps):
            self.location = (random.randint(5,screenDimensions[0]-20), random.randint(5,screenDimensions[1]-20))
            time.sleep(0.5)
            self.numJumps -= 1
        if self.numJumps <= 0:
            Circle.numOfBalls -= 1

    def draw(self):
        pygame.draw.circle(screen, self.color, self.location, 20)

while True:
    inputNum = input("Enter number of circles: ")
    try:
        circleNum = int(inputNum)
    except Exception as e:
        print("Invalid input")
        continue
    if circleNum <= 0:
        print("Try again")
        continue
    break
circles = []
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
screenDimensions = (WIDTH, HEIGHT)
pygame.display.set_caption("Display a ball")

for i in range(circleNum):
    circle = Circle()
    circles.append(circle)
for circle in circles:
    threading.Thread(target=circle.jump, daemon=True).start()

running = True
while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.fill("black")

    for circle in circles:
        if circle.numJumps <=0:
            circles.remove(circle)
        circle.draw()

    if Circle.numOfBalls == 0:
        pygame.quit()

    pygame.display.update()

pygame.quit()