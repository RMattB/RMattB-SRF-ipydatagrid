Feature: Delete data in grid
  As a user
  I want to delete data in the data grid
  So that I can remove unwanted farm data

  Scenario: Delete a grid cell value
    Given I focus on the "category" grid cell in row 2
    When I use the keyboard to delete the grid cell contents
    Then the grid cell value should be empty
    # Put the original value back for later tests
    And I enter a grid cell value of "chicken meat" for "category"

  Scenario: Delete all grid cell values in a row
    Given I select row 3
    When I use the keyboard to delete the grid cell contents
    Then all grid cell values in row 3 should be empty
