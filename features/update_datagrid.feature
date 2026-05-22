Feature: Update data in grid
  As a user
  I want to update data in the data grid
  So that I can edit my farm data

  Scenario: Update a grid cell value
    Given I am focused on col 1 in row 3
    When I enter a grid cell value of "test-edit03" for "category"
    Then I should see a grid cell value of "test-edit03" for "category"
