import math
import os
import random
import time

import pandas as pd
import pygame


SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (150, 150, 150)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
LIGHT_BLUE = (100, 100, 255)

NUM_TARGETS = 8
TRIALS_PER_TARGET = 3
TARGET_RADIUS = 30

FIXED_REACH_RADIUS = 500
RANDOM_REACH_RADIUS_MIN = 200
RANDOM_REACH_RADIUS_MAX = 550

WAIT_TIME_MIN = 2.0
WAIT_TIME_MAX = 3.0
MOVEMENT_DURATION = 2.0


SUBJECT_ID = input("Subject ID: ").strip() or "unknown"

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Upper Limb Reaching Task")
clock = pygame.time.Clock()
font = pygame.font.SysFont("malgungothic", 40)

center_x = SCREEN_WIDTH // 2
center_y = SCREEN_HEIGHT // 2
center_pos = (center_x, center_y)

fixed_target_positions = []
for target_index in range(NUM_TARGETS):
    target_angle = (2 * math.pi / NUM_TARGETS) * target_index
    x = center_x + FIXED_REACH_RADIUS * math.cos(target_angle)
    y = center_y + FIXED_REACH_RADIUS * math.sin(target_angle)
    fixed_target_positions.append((int(x), int(y)))


def check_collision(point, circle_center, radius):
    dist_x = point[0] - circle_center[0]
    dist_y = point[1] - circle_center[1]
    return math.hypot(dist_x, dist_y) <= radius


def draw_text(text, pos, color=WHITE, small=False):
    active_font = pygame.font.SysFont("malgungothic", 30 if small else 40)
    surface = active_font.render(text, True, color)
    screen.blit(surface, pos)
    return surface


def get_experiment_mode():
    screen.fill(BLACK)
    title = font.render("Select experiment mode", True, WHITE)
    line2 = pygame.font.SysFont("malgungothic", 30).render(
        "1: Fixed-distance targets in 8 directions",
        True,
        WHITE,
    )
    line3 = pygame.font.SysFont("malgungothic", 30).render(
        "2: Random-distance targets in 8 directions",
        True,
        WHITE,
    )
    screen.blit(title, title.get_rect(center=(center_x, center_y - 80)))
    screen.blit(line2, line2.get_rect(center=(center_x, center_y)))
    screen.blit(line3, line3.get_rect(center=(center_x, center_y + 50)))
    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    return 1
                if event.key == pygame.K_2:
                    return 2
        clock.tick(FPS)


def get_target_position(mode, target_index):
    if mode == 1:
        return fixed_target_positions[target_index], FIXED_REACH_RADIUS

    target_angle = (2 * math.pi / NUM_TARGETS) * target_index
    reach_radius = random.uniform(RANDOM_REACH_RADIUS_MIN, RANDOM_REACH_RADIUS_MAX)
    x = center_x + reach_radius * math.cos(target_angle)
    y = center_y + reach_radius * math.sin(target_angle)
    return (int(x), int(y)), reach_radius


def wait_for_center(trial_num, total_trials, mode):
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

        screen.fill(BLACK)
        if mode == 1:
            for pos in fixed_target_positions:
                pygame.draw.circle(screen, GRAY, pos, TARGET_RADIUS)

        draw_text(f"Trial: {trial_num} / {total_trials} - move to center", (20, 20))
        mouse_pos = pygame.mouse.get_pos()
        center_color = LIGHT_BLUE if check_collision(mouse_pos, center_pos, TARGET_RADIUS) else BLUE
        pygame.draw.circle(screen, center_color, center_pos, TARGET_RADIUS)
        pygame.display.flip()

        if center_color == LIGHT_BLUE:
            waiting = False
        clock.tick(FPS)


def run_trial(mode, trial_num, total_trials, target_index):
    target_pos, reach_radius = get_target_position(mode, target_index)
    wait_for_center(trial_num, total_trials, mode)

    wait_duration = random.uniform(WAIT_TIME_MIN, WAIT_TIME_MAX)
    time.sleep(wait_duration)

    go_time = time.time()
    result = "Fail"
    movement_time = MOVEMENT_DURATION

    while time.time() - go_time <= MOVEMENT_DURATION:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

        screen.fill(BLACK)
        if mode == 1:
            for pos in fixed_target_positions:
                pygame.draw.circle(screen, GRAY, pos, TARGET_RADIUS)

        pygame.draw.circle(screen, BLUE, center_pos, TARGET_RADIUS)
        pygame.draw.circle(screen, GREEN, target_pos, TARGET_RADIUS)
        draw_text(f"Trial: {trial_num} / {total_trials} - reach the target", (20, 20))
        pygame.display.flip()

        mouse_pos = pygame.mouse.get_pos()
        if check_collision(mouse_pos, target_pos, TARGET_RADIUS):
            result = "Success"
            movement_time = time.time() - go_time
            break

        clock.tick(FPS)

    return {
        "subject_id": SUBJECT_ID,
        "experiment_mode": mode,
        "trial_num": trial_num,
        "target_direction": target_index,
        "target_pos_x": target_pos[0],
        "target_pos_y": target_pos[1],
        "target_radius": round(reach_radius, 2),
        "go_timestamp": go_time,
        "wait_duration": round(wait_duration, 4),
        "result": result,
        "movement_time": round(movement_time, 4),
    }


def run_experiment(mode):
    trial_list = []
    for target_index in range(NUM_TARGETS):
        trial_list.extend([target_index] * TRIALS_PER_TARGET)
    random.shuffle(trial_list)

    total_trials = len(trial_list)
    log_data = []

    for index, target_index in enumerate(trial_list, start=1):
        log_data.append(run_trial(mode, index, total_trials, target_index))
        time.sleep(0.3)

    save_log(log_data)
    show_end_screen()


def save_log(data):
    df = pd.DataFrame(data)
    os.makedirs("results", exist_ok=True)
    mode_info = "fixed" if data[0]["experiment_mode"] == 1 else "random"
    filename = f"results/log_{SUBJECT_ID}_{mode_info}.csv"
    df.to_csv(filename, index=False, encoding="utf-8-sig")
    print(f"Saved experiment log: {filename}")


def show_end_screen():
    screen.fill(BLACK)
    text_surface = font.render("Experiment complete", True, WHITE)
    text_rect = text_surface.get_rect(center=(center_x, center_y))
    screen.blit(text_surface, text_rect)
    pygame.display.flip()
    time.sleep(5)


if __name__ == "__main__":
    selected_mode = get_experiment_mode()
    run_experiment(selected_mode)
    pygame.quit()
