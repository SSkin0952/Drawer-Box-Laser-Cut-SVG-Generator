from dataclasses import dataclass

@dataclass
class Placement:
    part: object
    x: float
    y: float
    rotated: bool

def try_pack(parts, SHEET_WIDTH_MM, SHEET_HEIGHT_MM, PART_SPACING_MM=2, SHEET_MARGIN_MM=2) -> list[list[Placement]]:
    usable_width = SHEET_WIDTH_MM - 2 * SHEET_MARGIN_MM
    usable_height = SHEET_HEIGHT_MM - 2 * SHEET_MARGIN_MM

    remaining = sorted(parts, key=lambda item: max(item.width_mm, item.height_mm), reverse=True)
    sheets: list[list[Placement]] = []

    while remaining:
        sheet: list[Placement] = []
        x = SHEET_MARGIN_MM
        y = SHEET_MARGIN_MM
        row_height = 0.0
        placed_indexes: list[int] = []

        for index, part in enumerate(remaining):
            orientations = [(part.width_mm, part.height_mm, False)]
            if part.width_mm != part.height_mm:
                orientations.append((part.height_mm, part.width_mm, True))

            selected = None
            for width, height, rotated in orientations:
                if width > usable_width or height > usable_height:
                    continue

                candidate_x = x
                candidate_y = y
                candidate_row_height = row_height

                if candidate_x + width > SHEET_WIDTH_MM - SHEET_MARGIN_MM:
                    candidate_x = SHEET_MARGIN_MM
                    candidate_y = y + row_height + PART_SPACING_MM
                    candidate_row_height = 0.0

                if candidate_y + height <= SHEET_HEIGHT_MM - SHEET_MARGIN_MM:
                    selected = (
                        candidate_x,
                        candidate_y,
                        max(candidate_row_height, height),
                        width,
                        rotated,
                    )
                    break

            if selected is None:
                continue

            px, py, new_row_height, placed_width, rotated = selected
            sheet.append(Placement(part, px, py, rotated))
            x = px + placed_width + PART_SPACING_MM
            y = py
            row_height = new_row_height
            placed_indexes.append(index)

        if not sheet:
            too_large = remaining[0]
            raise ValueError(
                f"{too_large.name} cannot fit on the selected sheet, "
                "even after rotation."
            )

        for index in reversed(placed_indexes):
            remaining.pop(index)

        sheets.append(sheet)

    return sheets
