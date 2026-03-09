@task-management
Feature: Task Management
  Users can create, update, complete, and archive tasks
  to manage their daily planning workflow.

  @smoke
  Scenario: Create a task with title and due date
    Given user is authenticated
    When user creates task "Complete report" with due date "2025-03-15"
    Then task is saved in database
    And task appears in user's task list

  Scenario: Create a task with minimal data
    Given user is authenticated
    When user creates task "Quick note"
    Then task is saved in database

  @smoke
  Scenario: Complete a task
    Given user is authenticated
    And user has tasks in their list
    When user marks task as complete
    Then task status changes to completed
    And task is moved to completed list

  Scenario: Update task details
    Given user is authenticated
    And user has tasks in their list
    When user updates task "Complete report" with due date "2025-04-01"
    Then task is saved in database

  Scenario: Archive a completed task
    Given user is authenticated
    And user has completed tasks
    When user archives task "Complete report"
    Then task is moved to archive

  Scenario: View all tasks
    Given user is authenticated
    And user has tasks in their list
    When user views their task list
    Then all tasks are displayed
    And tasks are sorted by due date

  Scenario: Filter tasks by status
    Given user is authenticated
    And user has tasks in their list
    When user filters tasks by status "active"
    Then only active tasks are displayed

  Scenario: Delete a task
    Given user is authenticated
    And user has tasks in their list
    When user deletes task "Quick note"
    Then task is removed from database

  Scenario Outline: Create task with different priorities
    Given user is authenticated
    When user creates task "<title>" with due date "<date>"
    Then task is saved in database

    Examples:
      | title           | date       |
      | High priority   | 2025-03-10 |
      | Medium priority | 2025-03-20 |
      | Low priority    | 2025-03-30 |
