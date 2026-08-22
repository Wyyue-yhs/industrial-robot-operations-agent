# W03-D02 lifetime and const evidence

## Lifetime map

```text
main owns Task task
  |
  +-- by_value(task)
  |     owns a separate parameter copy
  |     copy dies when by_value returns
  |
  +-- by_borrow(task)
  |     const reference borrows main's Task
  |     borrow must end before main's Task dies
  |
  +-- by_pointer(&task)
  |     const pointer observes main's Task and may be null
  |     pointer does not own or extend the Task lifetime
  |
main scope exits
  |
  +-- main's Task is destroyed automatically
```

A non-null pointer can still be dangling. Nullability says whether an object may
be absent; it does not prove that a non-null address still identifies a live
object.

## Parameter decision table

| Requirement | Parameter type | Owner | Nullable | Validity rule |
|---|---|---|---|---|
| Independent snapshot | `Task` | Callee owns its copy | No | Copy lives through the call |
| Required read-only observation | `const Task&` | Caller | No | Owner must outlive the borrow |
| Optional read-only observation | `const Task*` | Caller | Yes | Check null, then owner must remain alive |

The raw pointer is an observer, not an owner. None of these borrowed forms may be
saved beyond the owner's lifetime. Resource ownership transfer is deliberately
deferred to W03-D03.

## Verified checks

The project registers five tests selected by `^core\.task_`:

1. D01 task demo output.
2. D01 Task contract and validation.
3. D02 four-line lifetime demo.
4. Copy value equality plus address inequality.
5. Controlled rejection of a non-const reference bound to a const Task.

The dangerous dangling-reference case is reviewed conceptually and is not run.
The source directories `app`, `include`, `src`, and `tests` contain no
manual allocation expressions.

These checks demonstrate only the local C++ contracts. They do not prove ROS 2
callback lifetime, concurrent behavior, hardware behavior, or physical safety.
