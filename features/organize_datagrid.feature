Feature: Organize data in grid
  As a user
  I want to organize data in the data grid
  So that I can categorize my farm data hierarchically

  Scenario: Categorize an existing grid cell value hierarchically
    Given I am focused on col 1 in row 1
    Then I should see the grid cell is focused
    When I use keyboard Alt+Shift+Right to move the value right
    Then I should see the grid cell is focused
    Then I should see a grid cell value of "duck meat" for "subcategory"
    When I use keyboard Alt+Shift+Left to move the value left
    Then I should see the grid cell is focused
    Then I should see a grid cell value of "duck meat" for "category"

  Scenario: Categorize a new grid cell value hierarchically
    Given I am focused on col 1 in row 10
    Then I should see the grid cell is focused
    When I enter a grid cell value of "test-cat10" for "category"
    Then I should see the grid cell is focused
    Then I should see a grid cell value of "test-cat10" for "category"
    Then I should see the grid cell value is explicit
    When I use keyboard Alt+Shift+Right to move the value right
    Then I should see the grid cell is focused
    # Trigger _on_cell_changed to confirm the moved value survives inheritance
    # recomputation — regression guard for the bug where _on_move marked
    # _user_data explicit but left grid.data filldown flag columns stale, causing
    # _on_cell_changed to re-inherit over the moved value.
    When I trigger grid cell changed
    Then I should see a grid cell value of "test-cat10" for "subcategory"
    Then I should see the grid cell value is explicit
    When I use keyboard Alt+Shift+Right to move the value right
    Then I should see the grid cell is focused
    When I trigger grid cell changed
    Then I should see a grid cell value of "test-cat10" for "sub-subcategory"
    Then I should see the grid cell value is explicit
    When I use keyboard Alt+Shift+Left to move the value left
    Then I should see the grid cell is focused
    When I trigger grid cell changed
    Then I should see a grid cell value of "test-cat10" for "subcategory"
    Then I should see the grid cell value is explicit
    When I use keyboard Alt+Shift+Left to move the value left
    Then I should see the grid cell is focused
    When I trigger grid cell changed
    Then I should see a grid cell value of "test-cat10" for "category"
    Then I should see the grid cell value is explicit
    # Verify adjacent blank rows inherit the new category value — regression guard
    # for Chunk 6: edit a hierarchy grid cell, verify rows below update their
    # filldown-filled display.
    Then I should see row 11 inherits "test-cat10" for "category"

  Scenario: Reorder a single row
    Given I am focused on col 1 in row 2
    When I press Alt+Shift+Up to move row up
    Then the row should be at position 1
    Then I should see the grid cell in row 1 is focused
    And the previous row 1 should be at position 2
    Given I am focused on col 1 in row 1
    When I press Alt+Shift+Down to move row down
    Then the row should be at position 2
    Then I should see the grid cell in row 2 is focused
    And the previous row 1 should be at position 1
