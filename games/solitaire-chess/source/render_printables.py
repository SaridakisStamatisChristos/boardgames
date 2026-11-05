#!/usr/bin/env python3
"""Regenerate printable Capture Atlas card decks and answer keys from archived CSV.

These publications are newly rendered, semantically equivalent editions, not
byte-for-byte copies of the original binaries created in ChatGPT.
"""
import argparse
import csv
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from verify_archive import read_cards

W, H = A4
NAVY = HexColor("#172B4D")
BLUE = HexColor("#2B5D8C")
PAPER = HexColor("#F6F9FD")
INK = HexColor("#102338")
CHECK = HexColor("#E5EFF9")
WHITE = HexColor("#FFFFFF")

def board_at(canvas, x, top, card, size):
    board = card["board_fen4"].split("/")
    for row in range(4):
        for col in range(4):
            square_x = x + col * size
            square_y = top - (row + 1) * size
            canvas.setFillColor(CHECK if (row + col) % 2 else WHITE)
            canvas.rect(square_x, square_y, size, size, fill=1, stroke=0)
            piece = board[row][col]
            if piece != ".":
                canvas.setFillColor(BLUE)
                canvas.circle(square_x + size / 2, square_y + size / 2, size * .34, stroke=0, fill=1)
                canvas.setFillColor(WHITE)
                canvas.setFont("Helvetica-Bold", size * .45)
                canvas.drawCentredString(square_x + size/2, square_y + size*.35, piece)
    canvas.setLineWidth(1.1)
    canvas.setStrokeColor(NAVY)
    canvas.rect(x, top-4*size, size*4, size*4, stroke=1, fill=0)

def card_at(canvas, card, x, y, w, h):
    pad = 18
    canvas.setFillColor(WHITE)
    canvas.rect(x+pad/3, y+pad/3, w-2*pad/3, h-2*pad/3, fill=1, stroke=0)
    canvas.setFillColor(NAVY)
    canvas.setFont("Helvetica-Bold", 15)
    canvas.drawString(x+pad, y+h-35, card["card_id"])
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(BLUE)
    canvas.drawRightString(x+w-pad, y+h-34, f'{card["piece_count"]} pieces')
    canvas.setFont("Helvetica", 9)
    canvas.drawString(x+pad, y+h-52, f'Captures required: {int(card["piece_count"])-1}')
    bsize = min((w-60)/4, (h-114)/4, 51)
    bx = x+(w-4*bsize)/2
    by = y+h-72
    board_at(canvas, bx, by, card, bsize)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(INK)
    canvas.drawCentredString(x+w/2, max(y+15, by-4*bsize-19), "Use only capturing moves. Leave one piece.")
    canvas.setFont("Helvetica", 7)
    canvas.drawCentredString(x+w/2, y+8, "Unofficial Capture Atlas expansion")

def card_deck(cards, destination, book=False):
    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(target), pagesize=A4, pageCompression=1)
    c.setTitle("Capture Atlas - Printable 4x4 Solitaire Chess Cards")
    count = 0
    if book:
        c.setFillColor(NAVY)
        c.setFont("Helvetica-Bold", 24)
        c.drawString(42, H-90, "Capture Atlas")
        c.setFont("Helvetica", 14)
        c.drawString(42, H-123, "Unofficial 4x4 Solitaire Chess puzzle book")
        c.setFont("Helvetica", 10)
        for i, line in enumerate([
            "All pieces begin on the 4x4 board shown in each puzzle.",
            "Move exactly as chess pieces capture, and every move must capture.",
            "Pawns capture diagonally toward rank 4; there is no check or promotion.",
            "Finish with one piece. When a king is present, keep it.",
            "The supplied solutions and printable cards use identical puzzle IDs.",
            "This independent expansion is not affiliated with the game publisher.",
        ]):
            c.drawString(42, H-180-i*22, line)
        c.showPage()
    for card in cards:
        idx = count % 4
        if idx == 0 and not book:
            c.setDash(3, 4)
            c.setStrokeColor(HexColor("#BAC5D2"))
            c.setLineWidth(.5)
            c.line(W/2, 0, W/2, H)
            c.line(0, H/2, W, H/2)
            c.setDash()
        x = (idx % 2) * W/2
        y = H/2 if idx < 2 else 0
        card_at(c, card, x, y, W/2, H/2)
        count += 1
        if count % 4 == 0:
            c.showPage()
    if count % 4:
        c.showPage()
    c.save()
    print(f"Created {target}: {count:,} challenges, {(count+3)//4 + int(book):,} pages")

def answer_key(cards, destination):
    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(target), pagesize=A4, pageCompression=1)
    c.setTitle("Capture Atlas - All Verified Winning Solutions")
    page, y = 0, 0
    count = 0
    for row in cards:
        if count % 17 == 0:
            if count: c.showPage()
            page += 1
            c.setFillColor(NAVY)
            c.setFont("Helvetica-Bold", 15)
            c.drawString(36, H-40, "Capture Atlas - Answer Key")
            c.setFont("Helvetica", 9)
            c.drawRightString(W-36, H-40, f"Page {page}")
            y = H-80
        c.setFillColor(NAVY)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(38, y, row["card_id"])
        c.setFillColor(INK)
        c.setFont("Helvetica", 7.4)
        captures = row["winning_solution"].split(" ; ")
        midpoint = (len(captures)+1)//2
        c.drawString(110, y, " ; ".join(captures[:midpoint]))
        if len(captures) > midpoint:
            c.drawString(110, y-13, " ; ".join(captures[midpoint:]))
        c.setFont("Helvetica-Oblique", 7)
        c.drawString(110, y-25, f'Final: {row["winner_piece"]} on {row["winner_square"]}')
        y -= 42
        count += 1
    if count: c.showPage()
    c.save()
    print(f"Created {target}: {count:,} solutions, {page:,} pages")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=Path(__file__).resolve().parents[1]/"data"/"capture-atlas-28000")
    ap.add_argument("--output", type=Path, default=Path("dist"))
    ap.add_argument("--limit", type=int, default=0, help="Smoke-test prefix only")
    ap.add_argument("--tier", type=int, choices=range(4, 11), help="Only one piece-count tier")
    ap.add_argument("--skip-book", action="store_true")
    args = ap.parse_args()
    cards = list(read_cards(args.data))
    if args.tier:
        cards = [c for c in cards if int(c["piece_count"]) == args.tier]
    if args.limit:
        cards = cards[:args.limit]
    suffix = f"_piececount_{args.tier}" if args.tier else "_all"
    card_deck(cards, args.output/f"Capture_Atlas{suffix}_Cards_A4.pdf")
    answer_key(cards, args.output/f"Capture_Atlas{suffix}_Solutions.pdf")
    if not args.skip_book:
        card_deck(cards, args.output/f"Capture_Atlas{suffix}_Puzzle_Book.pdf", book=True)

if __name__ == "__main__":
    main()
