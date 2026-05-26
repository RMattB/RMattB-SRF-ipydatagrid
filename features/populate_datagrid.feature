Feature: Populate data in grid
  As a user
  I want to populate data in the data grid
  So that I can add new farm data

  Scenario: Enter data in the first blank grid row
    Given I am focused on col 1 in row 4
    When I enter a grid cell value of "test-edit04" for "category"
    And I enter a grid cell value of "test-edit04" for "subcategory"
    And I enter a grid cell value of "test-edit04" for "sub-subcategory"
    And I enter a grid cell value of "test-edit04" for "item or task"
    And I enter a grid cell value of "test-edit04" for "supplier"
    And I save the notebook
    Then the grid cell values should be saved in the notebook
