import os
import sys

import pygame

from ai import ChessAI
from board import Board

USE_UNICODE_PIECES = False

BOARD_WIDTH = 800
BOARD_HEIGHT = 800
PANEL_WIDTH = 300

WIDTH = BOARD_WIDTH + PANEL_WIDTH
HEIGHT = BOARD_HEIGHT
DIMENSION = 8
SQ_SIZE = BOARD_HEIGHT // DIMENSION
FPS = 60

THEME = {
    'light': (238, 238, 210),
    'dark': (118, 150, 86),
    'highlight': (186, 202, 43),
    'last_move': (245, 246, 130),
    'trace': (200, 200, 50),
    'capture': (255, 80, 80),
    'dot': (100, 100, 100, 80),
    'panel_bg': (40, 40, 40),
    'text': (240, 240, 240),
    'text_dim': (150, 150, 150),
    'border': (60, 60, 60),
    'button_hover': (100, 100, 100)

}

def resource_path(relative):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative)
    return os.path.join(relative)

class ChessGUI:
    # TODO: Promotion ui
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('Chess - Selección de Modo')

        icon_path = resource_path(os.path.join('assets', 'wQ.webp'))
        if os.path.exists(icon_path):
            icon_surface = pygame.image.load(icon_path)
            pygame.display.set_icon(icon_surface)

        self.clock = pygame.time.Clock()
        self.board = Board()

        self.game_mode = None
        self.ai_algorithm = None
        self.ai_options = ['IA Aleatoria', 'IA Greedy', 'IA 2ply', 'IA Minimax']

        try:
            self.font_coords = pygame.font.SysFont('Segoe UI', 14, bold=True)
            self.font_ui = pygame.font.SysFont('Segoe UI', 22)
            self.font_turn = pygame.font.SysFont('Segoe UI', 30, bold=True)
            self.font_history = pygame.font.SysFont('Consolas', 15)
            self.font_pieces = pygame.font.SysFont('Segoe UI Symbol', int(SQ_SIZE * 0.9))

            self.font_menu_title = pygame.font.SysFont('Segoe UI', 50, bold=True)
            self.font_menu_btn = pygame.font.SysFont('Segoe UI', 28)
        except:
            self.font_coords = pygame.font.SysFont('Arial', 12, bold=True)
            self.font_ui = pygame.font.SysFont('Arial', 20)
            self.font_turn = pygame.font.SysFont('Arial', 28, bold=True)
            self.font_history = pygame.font.SysFont('Monospace', 16)
            self.font_pieces = pygame.font.SysFont('Arial', int(SQ_SIZE * 0.8))
            self.font_menu_title = pygame.font.SysFont('Arial', 50, bold=True)
            self.font_menu_btn = pygame.font.SysFont('Arial', 28)

        self.images = {}
        if not USE_UNICODE_PIECES:
            self._load_images()

        self.selected_piece = None
        self.selected_pos = None
        self.dragging = False
        self.valid_moves = []
        self.last_move = None
        self.move_log = []

    def _load_images(self):
        pieces = {
            1: 'wP', 2: 'wR', 3: 'wN', 4: 'wB', 5: 'wQ', 6: 'wK',
            -1: 'bP', -2: 'bR', -3: 'bN', -4: 'bB', -5: 'bQ', -6: 'bK'
        }
        for code, name in pieces.items():
            path = resource_path(os.path.join('assets', f'{name}.webp'))
            if os.path.exists(path):
                image = pygame.image.load(path)
                self.images[code] = pygame.transform.smoothscale(image, (SQ_SIZE, SQ_SIZE))
            else:
                self.images[code] = None

    def _show_menu(self):
        menu_running = True
        state = 'main'

        while menu_running:
            self.clock.tick(FPS)
            self.screen.fill(THEME['panel_bg'])

            self._draw_menu_background()

            mx, my = pygame.mouse.get_pos()
            click = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        click = True

            if state == 'main':
                self._draw_text_centered('AJEDREZ', -150, self.font_menu_title, THEME['highlight'])
                self._draw_text_centered('Selecciona modo de juego', -80, self.font_ui, THEME['text_dim'])

                if self._draw_button('Jugador vs Jugador', 0, mx, my, click):
                    self.game_mode = 'pvp'
                    self.ai_algorithm = None
                    return True

                if self._draw_button('Jugador vs IA', 80, mx, my, click):
                    state = 'ai_select'

            elif state == 'ai_select':
                self._draw_text_centered('SELECCIONA IA', -200, self.font_menu_title, THEME['highlight'])

                start_y = -100
                gap = 70

                for i, ai_name in enumerate(self.ai_options):
                    if self._draw_button(ai_name, start_y + (i * gap), mx, my, click):
                        self.game_mode = 'ai'
                        self.ai_algorithm = ai_name
                        return True

                back_y = start_y + (len(self.ai_options) * gap) + 40
                if self._draw_button('Volver', back_y, mx, my, click, color=THEME['capture']):
                    state = 'main'

            pygame.display.flip()
        return False

    def _draw_button(self, text, y_offset, mx, my, click, color=THEME['border']):
        btn_w, btn_h = 350, 55
        center_x, center_y = WIDTH // 2, HEIGHT // 2 + y_offset
        rect = pygame.Rect(center_x - btn_w // 2, center_y - btn_h // 2, btn_w, btn_h)

        hover = rect.collidepoint((mx, my))

        bg_color = THEME['button_hover'] if hover else color
        text_color = THEME['text']

        pygame.draw.rect(self.screen, (20, 20, 20), (rect.x + 4, rect.y + 4, btn_w, btn_h), border_radius=8)

        pygame.draw.rect(self.screen, bg_color, rect, border_radius=8)

        pygame.draw.rect(self.screen, (200, 200, 200) if hover else (100, 100, 100), rect, 2, border_radius=8)

        text_surf = self.font_menu_btn.render(text, True, text_color)
        text_rect = text_surf.get_rect(center=rect.center)
        self.screen.blit(text_surf, text_rect)

        return click and hover

    def _draw_text_centered(self, text, y_offset, font, color):
        s = font.render(text, True, color)
        r = s.get_rect(center=(WIDTH // 2, HEIGHT // 2 + y_offset))
        self.screen.blit(s, r)

    def _draw_menu_background(self):

        for r in range(0, HEIGHT, SQ_SIZE * 2):
            for c in range(0, WIDTH, SQ_SIZE * 2):
                pygame.draw.rect(self.screen, (50, 50, 50), (c, r, SQ_SIZE, SQ_SIZE))

    def run(self):

        if not self._show_menu():
            pygame.quit()
            return

        mode_str = f'Vs {self.ai_algorithm}' if self.game_mode == 'ai' else 'PvP'
        pygame.display.set_caption(f'Chess - {mode_str}')

        running = True
        while running:
            self.clock.tick(FPS)

            if self.game_mode == 'ai' and self.board.turn == -1 and self.board.state:
                ai = ChessAI()
                move = ai.get_move(self.board, self.ai_algorithm)

                if move:
                    piece, start, end = move
                    valid_moves = self.board.get_valid_moves(piece, start)
                    self.board.move_piece(valid_moves, piece, start, end)

                    self.last_move = (start, end)
                    self._check_game_over()

                continue

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if self.board.state:

                    if self.game_mode == 'ai' and self.board.turn == -1:
                        continue

                    if event.type == pygame.MOUSEBUTTONDOWN:
                        self._handle_mouse_down(event.pos)
                    elif event.type == pygame.MOUSEBUTTONUP:
                        self._handle_mouse_up(event.pos)

            self._draw_state()
            pygame.display.flip()
        pygame.quit()

    def _show_promotion_menu(self, move_dest):
        p_row, p_col = move_dest
        color = 1 if self.selected_piece > 0 else -1

        # Standard Chess.com order: Queen, Knight, Rook, Bishop
        # We use absolute IDs (5, 3, 2, 4) to prevent color crashes
        options = [5, 3, 2, 4]

        # Direction:
        # If White (row 0), stack Down (+1).
        # If Black (row 7), stack Up (-1).
        direction = 1 if p_row == 0 else -1

        promoting = True
        while promoting:
            self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.event.post(pygame.event.Event(pygame.QUIT))
                    return

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mx, my = pygame.mouse.get_pos()

                        for i, piece_code in enumerate(options):
                            opt_row = p_row + (i * direction)
                            rect = pygame.Rect(p_col * SQ_SIZE, opt_row * SQ_SIZE, SQ_SIZE, SQ_SIZE)

                            if rect.collidepoint(mx, my):
                                self._complete_promotion(move_dest, piece_code)
                                promoting = False
                                break

            self._draw_state()

            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(120)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))

            for i, piece_code in enumerate(options):
                opt_row = p_row + (i * direction)
                x = p_col * SQ_SIZE
                y = opt_row * SQ_SIZE

                center = (x + SQ_SIZE // 2, y + SQ_SIZE // 2)

                pygame.draw.circle(self.screen, (0, 0, 0, 100), (center[0] + 2, center[1] + 4), SQ_SIZE // 2 - 2)

                mx, my = pygame.mouse.get_pos()
                rect = pygame.Rect(x, y, SQ_SIZE, SQ_SIZE)
                bg_color = (255, 255, 255) if rect.collidepoint(mx, my) else (230, 230, 230)

                pygame.draw.circle(self.screen, bg_color, center, SQ_SIZE // 2 - 4)

                self._draw_single_piece(piece_code * color, x, y)

            pygame.display.flip()

    def _complete_promotion(self, move_dest, promoted_piece_code):
        move_str = self._get_move_notation(self.selected_piece, self.selected_pos, move_dest)

        success = self.board.move_piece(
            self.valid_moves,
            self.selected_piece,
            self.selected_pos,
            move_dest,
            promotion=promoted_piece_code
        )

        if success:
            self.last_move = (self.selected_pos, move_dest)

            notation_map = {5: 'Q', 2: 'R', 4: 'B', 3: 'N'}
            suffix = "=" + notation_map.get(promoted_piece_code, 'Q')
            self.move_log.append(move_str + suffix)

            self._check_game_over()

        # Reset selection
        self.dragging = False
        self.selected_piece = None
        self.selected_pos = None
        self.valid_moves = []

    def _handle_mouse_down(self, pos):
        if pos[0] > BOARD_WIDTH: return
        col, row = pos[0] // SQ_SIZE, pos[1] // SQ_SIZE

        if not (0 <= row < 8 and 0 <= col < 8): return

        piece = self.board.board[row][col]

        if piece != 0 and (piece > 0) == (self.board.turn > 0):
            self.selected_piece = piece
            self.selected_pos = (row, col)
            self.dragging = True
            self.valid_moves = self.board.get_valid_moves(piece, (row, col))

    def _handle_mouse_up(self, pos):
        if self.dragging:
            col, row = pos[0] // SQ_SIZE, pos[1] // SQ_SIZE
            move_dest = (row, col)

            if move_dest in self.valid_moves:
                move_str = self._get_move_notation(self.selected_piece, self.selected_pos, move_dest)
                piece_type = abs(self.selected_piece)
                if piece_type == 1 and (move_dest[0] == 0 or move_dest[0] == 7):
                    self._show_promotion_menu(move_dest)
                    return

                success = self.board.move_piece(self.valid_moves, self.selected_piece, self.selected_pos, move_dest)

                if success:
                    self.last_move = (self.selected_pos, move_dest)
                    if self.board.is_in_check(self.board.turn):
                        if not self._has_any_moves(self.board.turn):
                            move_str += '#'
                        else:
                            move_str += '+'

                    self.move_log.append(move_str)
                    self._check_game_over()

            self.dragging = False
            self.selected_piece = None
            self.selected_pos = None
            self.valid_moves = []

    def _has_any_moves(self, turn):
        for r in range(8):
            for c in range(8):
                p = self.board.board[r][c]
                if p != 0 and (p > 0) == (turn > 0):
                    if self.board.get_valid_moves(p, (r, c)):
                        return True
        return False

    def _check_game_over(self):
        # First check insufficient material
        self.board.draw_conditions()

        # If already marked as draw
        if not self.board.state:
            return

        # Checkmate or stalemate
        if not self._has_any_moves(self.board.turn):
            self.board.state = False

    def _get_move_notation(self, piece, start, end):
        sr, sc = start
        er, ec = end
        piece_type = abs(piece)
        target = self.board.board[er][ec]
        files, ranks = 'abcdefgh', '87654321'
        start_sq = files[sc] + ranks[sr]
        end_sq = files[ec] + ranks[er]

        if piece_type == 6:
            if ec - sc == 2: return 'O-O'
            if sc - ec == 2: return 'O-O-O'

        piece_map = {1: '', 2: 'R', 3: 'N', 4: 'B', 5: 'Q', 6: 'K'}
        letter = piece_map.get(piece_type, '')

        if target != 0 or (piece_type == 1 and sc != ec):
            if piece_type == 1: return f'{files[sc]}x{end_sq}'
            return f'{letter}x{end_sq}'

        return f'{letter}{end_sq}'

    def _draw_state(self):
        self._draw_board()
        self._draw_highlights()
        self._draw_pieces()
        self._draw_panel()
        if not self.board.state:
            self._draw_end_game_text()

    def _draw_board(self):
        for r in range(DIMENSION):
            for c in range(DIMENSION):
                color = THEME['light'] if (r + c) % 2 == 0 else THEME['dark']
                pygame.draw.rect(self.screen, color, (c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))

        if self.last_move:
            start, end = self.last_move
            for pos in [start, end]:
                s = pygame.Surface((SQ_SIZE, SQ_SIZE))
                s.set_alpha(100)
                s.fill(THEME['last_move'])
                self.screen.blit(s, (pos[1] * SQ_SIZE, pos[0] * SQ_SIZE))

        self._draw_coords()

    def _draw_coords(self):
        files = 'abcdefgh'
        ranks = '87654321'
        for r in range(8):
            for c in range(8):
                if c == 0:
                    color = THEME['light'] if r % 2 != 0 else THEME['dark']
                    label = self.font_coords.render(ranks[r], True, color)
                    self.screen.blit(label, (3, r * SQ_SIZE + 2))
                if r == 7:
                    color = THEME['light'] if c % 2 == 0 else THEME['dark']
                    label = self.font_coords.render(files[c], True, color)
                    self.screen.blit(label, (c * SQ_SIZE + SQ_SIZE - 12, (r + 1) * SQ_SIZE - 16))

    def _draw_highlights(self):
        if self.selected_pos:
            r, c = self.selected_pos
            s = pygame.Surface((SQ_SIZE, SQ_SIZE))
            s.set_alpha(150)
            s.fill(THEME['highlight'])
            self.screen.blit(s, (c * SQ_SIZE, r * SQ_SIZE))

        for r, c in self.valid_moves:
            target = self.board.board[r][c]
            if target != 0:
                s = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
                pygame.draw.circle(s, (0, 0, 0, 50), (SQ_SIZE // 2, SQ_SIZE // 2), SQ_SIZE // 2.2)
                pygame.draw.circle(s, THEME['capture'], (SQ_SIZE // 2, SQ_SIZE // 2), SQ_SIZE // 2.2, 5)
                self.screen.blit(s, (c * SQ_SIZE, r * SQ_SIZE))
            else:
                center = (c * SQ_SIZE + SQ_SIZE // 2, r * SQ_SIZE + SQ_SIZE // 2)
                pygame.draw.circle(self.screen, THEME['dot'], center, SQ_SIZE // 6)

    def _draw_pieces(self):
        for r in range(DIMENSION):
            for c in range(DIMENSION):
                piece = self.board.board[r][c]
                if piece != 0:
                    if self.dragging and (r, c) == self.selected_pos: continue
                    self._draw_single_piece(piece, c * SQ_SIZE, r * SQ_SIZE)

        if self.dragging and self.selected_piece:
            mx, my = pygame.mouse.get_pos()
            shadow_offset = 5
            self._draw_single_piece(self.selected_piece, mx - SQ_SIZE // 2 + shadow_offset,
                                    my - SQ_SIZE // 2 + shadow_offset, shadow=True)
            self._draw_single_piece(self.selected_piece, mx - SQ_SIZE // 2, my - SQ_SIZE // 2)

    def _draw_single_piece(self, piece, x, y, shadow=False):
        if USE_UNICODE_PIECES:
            symbols = {
                6: '♚', 5: '♛', 2: '♜', 4: '♝', 3: '♞', 1: '♟',
                -6: '♚', -5: '♛', -2: '♜', -4: '♝', -3: '♞', -1: '♟'
            }
            symbol = symbols.get(piece, '?')
            if shadow:
                color = (0, 0, 0, 100)
            else:
                color = (255, 255, 255) if piece > 0 else (20, 20, 20)
            text = self.font_pieces.render(symbol, True, color)
            if not shadow and piece > 0:
                outline = self.font_pieces.render(symbol, True, (0, 0, 0))
                rect = text.get_rect(center=(x + SQ_SIZE // 2, y + SQ_SIZE // 2))
                for ox, oy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                    self.screen.blit(outline, (rect.x + ox, rect.y + oy))
                self.screen.blit(text, rect)
            else:
                rect = text.get_rect(center=(x + SQ_SIZE // 2, y + SQ_SIZE // 2))
                self.screen.blit(text, rect)
        else:
            img = self.images.get(piece)
            if img:
                if shadow:
                    s = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)
                    pygame.draw.circle(s, (0, 0, 0, 80), (SQ_SIZE // 2, SQ_SIZE // 2), SQ_SIZE // 3)
                    self.screen.blit(s, (x, y))
                else:
                    self.screen.blit(img, (x, y))

    def _draw_panel(self):
        panel_rect = pygame.Rect(BOARD_WIDTH, 0, PANEL_WIDTH, HEIGHT)
        pygame.draw.rect(self.screen, THEME['panel_bg'], panel_rect)
        pygame.draw.line(self.screen, THEME['border'], (BOARD_WIDTH, 0), (BOARD_WIDTH, HEIGHT), 3)

        status_txt = 'Juegan BLANCAS' if self.board.turn == 1 else 'Juegan NEGRAS'
        color = THEME['text'] if self.board.turn == 1 else THEME['text_dim']
        text_surf = self.font_turn.render(status_txt, True, color)

        text_rect = text_surf.get_rect(center=(BOARD_WIDTH + PANEL_WIDTH // 2, 40))
        self.screen.blit(text_surf, text_rect)

        if self.game_mode == 'ai':
            vs_txt = self.font_ui.render(f'vs {self.ai_algorithm}', True, THEME['highlight'])
            vs_rect = vs_txt.get_rect(center=(BOARD_WIDTH + PANEL_WIDTH // 2, 70))
            self.screen.blit(vs_txt, vs_rect)

        pygame.draw.line(self.screen, THEME['border'], (BOARD_WIDTH + 20, 90), (WIDTH - 20, 90), 1)

        header = self.font_ui.render('Historial de Partida', True, THEME['text'])
        self.screen.blit(header, (BOARD_WIDTH + 20, 110))

        start_y = 150
        line_height = 28
        log_bg = pygame.Rect(BOARD_WIDTH + 20, start_y - 5, PANEL_WIDTH - 40, HEIGHT - start_y - 20)
        pygame.draw.rect(self.screen, (25, 25, 25), log_bg)
        pygame.draw.rect(self.screen, THEME['border'], log_bg, 1)

        moves_paired = []
        for i in range(0, len(self.move_log), 2):
            w = self.move_log[i]
            b = self.move_log[i + 1] if i + 1 < len(self.move_log) else ''
            moves_paired.append((i // 2 + 1, w, b))

        max_lines = 22
        if len(moves_paired) > max_lines:
            display_moves = moves_paired[-max_lines:]
        else:
            display_moves = moves_paired

        for i, (num, w, b) in enumerate(display_moves):
            y_pos = start_y + i * line_height
            if i % 2 == 0:
                pygame.draw.rect(self.screen, (35, 35, 35), (BOARD_WIDTH + 21, y_pos, PANEL_WIDTH - 42, line_height))

            num_surf = self.font_history.render(f'{num}.', True, THEME['text_dim'])
            self.screen.blit(num_surf, (BOARD_WIDTH + 30, y_pos + 5))
            w_surf = self.font_history.render(w, True, THEME['text'])
            self.screen.blit(w_surf, (BOARD_WIDTH + 80, y_pos + 5))
            b_surf = self.font_history.render(b, True, THEME['text'])
            self.screen.blit(b_surf, (BOARD_WIDTH + 180, y_pos + 5))

    def _draw_end_game_text(self):
        s = pygame.Surface((BOARD_WIDTH, HEIGHT))
        s.set_alpha(220)
        s.fill((0, 0, 0))
        self.screen.blit(s, (0, 0))

        winner = 'NEGRAS' if self.board.turn > 0 else 'BLANCAS'
        txt_str = f'¡VICTORIA PARA {winner}!' if self.board.is_in_check(self.board.turn) else 'TABLAS'

        text_shadow = self.font_turn.render(txt_str, True, (0, 0, 0))
        text_main = self.font_turn.render(txt_str, True, THEME['last_move'])

        center = (BOARD_WIDTH // 2, HEIGHT // 2)
        r_s = text_shadow.get_rect(center=(center[0] + 2, center[1] + 2))
        r_m = text_main.get_rect(center=center)

        self.screen.blit(text_shadow, r_s)
        self.screen.blit(text_main, r_m)

        sub = self.font_ui.render('Cierra la ventana para salir', True, (200, 200, 200))
        r_sub = sub.get_rect(center=(center[0], center[1] + 50))
        self.screen.blit(sub, r_sub)


if __name__ == '__main__':
    game = ChessGUI()
    game.run()
