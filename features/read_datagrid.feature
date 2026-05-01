Feature: Read data from grid
  As a user
  I want to read data from the data grid
  So that I can view my farm data

  Scenario: Start the notebook and see the data grid
    Given I am on the "root" page
    When I wait for the "category" grid cell to be visible
    Then I should see the "item or task" grid cell

  Scenario: Read data from a row
    Given I can see row 2
    Then I should see "example" in the "category" column
    And I should see "cover fence berms with barrier" in the "item or task" column
