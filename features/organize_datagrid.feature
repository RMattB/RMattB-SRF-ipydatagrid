Feature: Organize data in grid
  As a user
  I want to organize data in the data grid
  So that I can categorize my farm data hierarchically

  Scenario: Categorize an item hierarchically
    Given I am focused on col 1 in row 5
    When I enter a grid cell value of "test-cat05" for "category"
    Then I should see a grid cell value of "test-cat05" for "category"
    When I use keyboard Alt+Shift+Right to move the value right
    Then I should see a grid cell value of "test-cat05" for "subcategory"
    When I use keyboard Alt+Shift+Right to move the value right
    Then I should see a grid cell value of "test-cat05" for "sub-subcategory"
    When I use keyboard Alt+Shift+Left to move the value left
    Then I should see a grid cell value of "test-cat05" for "subcategory"
    When I use keyboard Alt+Shift+Left to move the value left
    Then I should see a grid cell value of "test-cat05" for "category"
