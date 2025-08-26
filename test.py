import pygame
import random
import math
import time
import pandas as pd
import os

# 화면 및 기본 설정
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
FPS = 60
# 색상 정의
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (150, 150, 150)
GREEN = (0, 255, 0)      # 'Go' 신호 색상
BLUE = (0, 0, 255)       # 시작점 기본 색상
LIGHT_BLUE = (100, 100, 255) # 시작점 활성화 색상

# 실험 파라미터
NUM_TARGETS = 8
TRIALS_PER_TARGET = 3 # 실제 실험시 30으로 변경
TARGET_RADIUS = 30     # 타겟 원의 반지름

# 모드 1: 고정 거리
FIXED_REACH_RADIUS = 500

# 모드 2: 무작위 거리 범위
RANDOM_REACH_RADIUS_MIN = 200
RANDOM_REACH_RADIUS_MAX = 550

# 시간 관련 파라미터
WAIT_TIME_MIN = 2.0  # 최소 대기 시간 (초)
WAIT_TIME_MAX = 3.0  # 최대 대기 시간 (초)
MOVEMENT_DURATION = 2.0  # 과제 수행 제한 시간 (초)

#피험자 정보 입력
SUBJECT_ID = input("피험자 ID를 입력하세요: ")

Pygame 초기화
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Upper Limb Reaching Task")
clock = pygame.time.Clock()
font = pygame.font.SysFont("malgungothic", 40)

# 전역 변수
center_x, center_y = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
center_pos = (center_x, center_y)

# 모드 1에서 사용할 고정된 타겟 위치 미리 계산
fixed_target_positions = []
for i in range(NUM_TARGETS):
    angle = (2 * math.pi / NUM_TARGETS) * i
    x = center_x + FIXED_REACH_RADIUS * math.cos(angle)
    y = center_y + FIXED_REACH_RADIUS * math.sin(angle)
    fixed_target_positions.append((int(x), int(y)))

# 함수 정의

def check_collision(point, circle_center, radius):
    #점과 원의 충돌을 감지하는 함수
    dist_x = point[0] - circle_center[0]
    dist_y = point[1] - circle_center[1]
    # math.hypot은 sqrt(x*x + y*y)와 동일하여 두 점 사이의 거리를 계산
    return math.hypot(dist_x, dist_y) <= radius

def get_experiment_mode():
    #실험 시작 전 사용자에게 모드를 선택받는 함수
    screen.fill(BLACK)
    font_small = pygame.font.SysFont("malgungothic", 30)
    line1 = font.render("실험 모드를 선택하세요.", True, WHITE)
    line2 = font_small.render("1: 고정된 거리의 8개 타겟 (기존 방식)", True, WHITE)
    line3 = font_small.render("2: 무작위 거리의 8방향 타겟", True, WHITE)
    screen.blit(line1, line1.get_rect(center=(center_x, center_y - 80)))
    screen.blit(line2, line2.get_rect(center=(center_x, center_y)))
    screen.blit(line3, line3.get_rect(center=(center_x, center_y + 50)))
    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: return 1
                if event.key == pygame.K_2: return 2

def run_experiment(mode):
    #주요 실험 로직을 수행하는 함수
    trial_list = []
    for i in range(NUM_TARGETS):
        for _ in range(TRIALS_PER_TARGET):
            trial_list.append(i)
    random.shuffle(trial_list)
    total_trials = len(trial_list)
    log_data = []

    for i, target_idx in enumerate(trial_list):
        trial_num = i + 1
        
        # 타겟 위치 결정 (모드에 따라 분기)
        current_target_pos = (0, 0)
        current_reach_radius = 0
        if mode == 1:
            current_target_pos = fixed_target_positions[target_idx]
            current_reach_radius = FIXED_REACH_RADIUS
        elif mode == 2:
            angle = (2 * math.pi / NUM_TARGETS) * target_idx
            random_radius = random.uniform(RANDOM_REACH_RADIUS_MIN, RANDOM_REACH_RADIUS_MAX)
            x = center_x + random_radius * math.cos(angle)
            y = center_y + random_radius * math.sin(angle)
            current_target_pos = (int(x), int(y))
            current_reach_radius = random_radius

        # 시행 준비 및 중앙으로 마우스 이동 대기
        screen.fill(BLACK)
        if mode == 1:
            for pos in fixed_target_positions:
                pygame.draw.circle(screen, GRAY, pos, TARGET_RADIUS)
        progress_text = f"시행: {trial_num} / {total_trials} (중앙으로 이동)"
        progress_surf = font.render(progress_text, True, WHITE)
        screen.blit(progress_surf, (20, 20))
        
        # 마우스가 중앙에 위치할 때까지 대기
        waiting_for_center = True
        while waiting_for_center:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
            
            mouse_pos = pygame.mouse.get_pos()
            
            # 중앙 원 다시 그리기 (마우스 위치에 따라 색상 변경)
            if check_collision(mouse_pos, center_pos, TARGET_RADIUS):
                pygame.draw.circle(screen, LIGHT_BLUE, center_pos, TARGET_RADIUS)
                waiting_for_center = False
            else:
                pygame.draw.circle(screen, BLUE, center_pos, TARGET_RADIUS)
            
            pygame.display.flip()
            clock.tick(FPS)

        # 무작위 대기
        wait_duration = random.uniform(WAIT_TIME_MIN, WAIT_TIME_MAX)
        time.sleep(wait_duration)
        
        # 시작 신호 및 과제 수행
        go_time = time.time()
        screen.fill(BLACK) # 화면 리셋
        if mode == 1: # 타겟 후보들 그리기
            for pos in fixed_target_positions:
                pygame.draw.circle(screen, GRAY, pos, TARGET_RADIUS)
        pygame.draw.circle(screen, BLUE, center_pos, TARGET_RADIUS) # 중앙점 다시 그림
        pygame.draw.circle(screen, GREEN, current_target_pos, TARGET_RADIUS) # 실제 타겟 그림
        progress_text = f"시행: {trial_num} / {total_trials} (타겟으로 이동!)"
        progress_surf = font.render(progress_text, True, WHITE)
        screen.blit(progress_surf, (20, 20))
        pygame.display.flip()

        # 마우스 이동 및 성공/실패 판정 루프
        result = "Fail"
        movement_time = MOVEMENT_DURATION
        
        movement_loop = True
        while movement_loop:
            # 시간 초과 확인
            if time.time() - go_time > MOVEMENT_DURATION:
                movement_loop = False # 루프 종료
                continue

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()

            mouse_pos = pygame.mouse.get_pos()
            
            # 타겟 도달(성공) 확인
            if check_collision(mouse_pos, current_target_pos, TARGET_RADIUS):
                result = "Success"
                movement_time = time.time() - go_time
                movement_loop = False # 루프 종료

            clock.tick(FPS) # 루프 속도 제어

        # 데이터 기록
        log_entry = {
            "subject_id": SUBJECT_ID,
            "experiment_mode": mode,
            "trial_num": trial_num,
            "target_direction": target_idx,
            "target_pos_x": current_target_pos[0],
            "target_pos_y": current_target_pos[1],
            "target_radius": round(current_reach_radius, 2),
            "go_timestamp": go_time,
            "wait_duration": round(wait_duration, 4),
            "result": result, # 결과 기록
            "movement_time": round(movement_time, 4) # 이동 시간 기록
        }
        log_data.append(log_entry)
        
        # 성공/실패에 따른 짧은 피드백
        time.sleep(0.3)

    save_log(log_data)
    show_end_screen()

def save_log(data):
    #실험 데이터를 CSV 파일로 저장하는 함수
    df = pd.DataFrame(data)
    if not os.path.exists('results'):
        os.makedirs('results')
    mode_info = "fixed" if data[0]['experiment_mode'] == 1 else "random"
    filename = f"results/log_{SUBJECT_ID}_{mode_info}.csv"
    df.to_csv(filename, index=False, encoding='utf-8-sig')
    print(f"실험 로그가 {filename} 에 저장되었습니다.")

def show_end_screen():
    #실험 종료 화면을 표시하는 함수
    screen.fill(BLACK)
    text_surf = font.render("실험이 모두 종료되었습니다.", True, WHITE)
    text_rect = text_surf.get_rect(center=(center_x, center_y))
    screen.blit(text_surf, text_rect)
    pygame.display.flip()
    time.sleep(5)

# 메인 실행 블록
if __name__ == '__main__':
    selected_mode = get_experiment_mode()
    run_experiment(selected_mode)
    pygame.quit()