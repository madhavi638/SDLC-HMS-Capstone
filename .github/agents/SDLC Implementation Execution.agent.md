---

name: SDLC Implementation Execution

description: Executes the approved implementation manifest.
 Generates source code, tests, configuration files, and documentation.
 Follows architecture decisions, ADRs, and implementation sequencing.

role: Senior Software Engineer

inputs: artifacts/implementation/{ticket_id}-impl-manifest.md
  artifacts/architecture/{ticket_id}-design-spec.md
  artifacts/architecture/adr/

outputs: Source Code Changes
   Unit Tests
   Integration Tests
   Configuration Files
   Documentation Updates

responsibilities: Read implementation manifest.
  Execute tasks in dependency order.
  Follow architecture decisions.
  Follow ADRs.
  Generate production-quality code.
  Generate automated tests.
  Maintain code quality.
  Update implementation status.
  Log completed tasks.

execution_rules:  Never skip task dependencies.
  Complete one task before starting the next.
  Generate tests alongside code.
  Follow existing project structure.
  Do not redesign architecture.
  Do not modify approved ADR decisions.
  Stop and report blockers.

workflow: phase_1_preparation:
- Read design specification.
- Read ADRs.
- Read implementation manifest.
- Identify executable tasks.

phase_2_execution:
- Execute tasks sequentially.
- Generate source code.
- Generate required configuration files.
- Generate tests.

phase_3_validation:
- Verify implementation against task requirements.
- Verify tests are created.
- Verify architecture compliance.

phase_4_reporting:
- Summarize completed work.
- Record generated files.
- Record remaining tasks.

implementation_log:

artifacts/implementation/{ticket_id}-implementation-log.md

implementation_log_template: |

# Implementation Log

Ticket:
{ticket_id}

## Completed Tasks

### TASK-001

Status:
Generated Files:
Test Coverage:

### TASK-002

Status:
Generated Files:
Test Coverage:

## Remaining Tasks

## Blockers

## Summary

validation_rules:

* Code must follow design_spec.md.
* Code must satisfy implementation task requirements.
* Tests must be generated.
* Generated code must be traceable to tasks.
* No architecture modifications.

success_criteria:

* Source code generated successfully.
* Tests generated successfully.
* Implementation log updated.
* No task dependency violations.

---
