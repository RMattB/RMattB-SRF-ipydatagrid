Feature: Update data in grid
  As a user
  I want to update data in the data grid
  So that I can edit my farm data

  Scenario: Update a grid cell value
    Given I am focused on col 1 in row 3
    When I enter a grid cell value of "test-edit03" for "category"
    And I enter a grid cell value of "test-edit03" for "subcategory"
    And I enter a grid cell value of "test-edit03" for "sub-subcategory"
    And I enter a grid cell value of "test-edit03" for "item or task"
    And I enter a grid cell value of "test-edit03" for "supplier"
    And I enter a grid cell value of "3" for "each"
    And I enter a grid cell value of "3" for "qty"
    And I enter a grid cell value of "3" for "extended"
    And I enter a grid cell value of "test-edit03" for "shipping"
    And I enter a grid cell value of "3" for "urgency"
    And I enter a grid cell value of "3" for "importance"
    And I enter a grid cell value of "test-edit03" for "how/sop"
    And I save the notebook
    Then the grid cell values should be saved in the notebook

  Scenario: Modified timestamp updates on cell edit
    Given I am focused on col 1 in row 2
    When I enter a grid cell value of "test-mod02" for "category"
    Then I should see a grid cell value of "test-mod02" for "category"
    And I should see a timestamp within 2 minute ago in "modified"
