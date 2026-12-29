# Ask ALYF

Ask ALYF adds an assistant to ERPNext so users can ask questions, find information, and get help working with documents without leaving the Desk.

It is built for teams that already use ERPNext and want a practical assistant inside their existing system, not a separate chat product with a separate permission model.

[![Ask ALYF: Tutorial and Review on YouTube](./assets/ask_alyf_video_thumbnail.jpg)](https://youtu.be/hDqQaanfPKE)

## What You Can Do

Use Ask ALYF to:

- ask questions about records, reports, configuration, and installed apps
- summarize documents and data that the current user is allowed to see
- create charts from ERPNext data
- generate PDFs from existing documents
- upload files and extract information from PDFs or images, when file upload is enabled
- navigate around Desk, open new forms, and jump to relevant fields
- create or update ERPNext documents in Agent mode, after explicit confirmation

Answers are shown in the chat bubble and can include formatted text, tables, code blocks, file links, and charts.

## Two Modes

Ask mode is for questions and research. The assistant can read permitted data, explain records, look up configuration, search documentation, and help users understand what is already in the system.

Agent mode is for taking action. The assistant can prepare changes such as creating, updating, submitting, cancelling, amending, renaming, or deleting documents. Before anything is changed, the user sees a proposal and must approve it.

## Field Writing Help

![Field Writing Help](./assets/ask_alyf_field_agent.gif)

Ask ALYF can also add a small sparkles button next to long text fields on Desk forms. Users can describe what they want written, and the assistant fills the field in place.

This is useful for descriptions, emails, internal notes, terms, and other longer text fields. After text is inserted, an *Undo* action is available for a few seconds.

The field assistant is available only to users with the **Ask ALYF User** role and when _Allow Field Agent_ is enabled in **Ask ALYF Settings**.

## Built For Frappe

Ask ALYF stays close to the Frappe Framework. It uses the existing Desk, the standard file uploader, **Frappe Charts**, and the same role-based permissions users already have in ERPNext.

The assistant does not become an all-powerful back door. If a user cannot read or change something through Frappe permissions, Ask ALYF should not be able to do it for them either.

## Voice Input

Users can type messages. In browsers that support the Web Speech API, the chat bubble also offers microphone input that turns speech into text.

## Skills

Skills are reusable instructions stored in the **Ask ALYF Skill** DocType. Use them to teach the assistant a procedure that your team repeats, such as how a document must be created in your company.

A skill has three parts:

- _Title_: a short name, for example `How to create an Expense Claim`. The assistant sees it when it decides which skill is relevant.
- _Description_: the instructions in Markdown. This is the actual skill content.
- _Allowed Roles_: the roles that may use the skill. A skill without roles is not available to anyone.

Every request lists the titles of the skills available to the current user's roles. When a title looks relevant, the assistant calls `read_skill` to load the full description and then follows it. Role access is checked again on read, so a user never receives a skill that is not assigned to one of their roles.

Skills are created and edited by users with the **System Manager** role. In Agent mode, users who may create an **Ask ALYF Skill** can also ask the assistant to write one for them with `write_skill`, which prepares a proposal that must be confirmed like any other write.

### Example Skill

Title:

```
How to create an Expense Claim
```

Description:

```markdown
- Find the Employee belonging to the current User (`Employee.user_id`)
- Fetch `Employee.company` and `Employee.expense_approver`
- Fetch `Company.default_payable_account`
- Fetch Expense Claim Type list
- Fetch Expense Claim meta data to know what fields are available
- Read attached docs, if any
- Create a new expense claim with one expense row per doc (`expense_date`, `expense_type`, `description`, and `amount`). Ignore taxes and advances.
- If things are missing (accounts, exchange rates, etc), guide the user on what needs to be configured or ask how to proceed
- After expense claim was created successfully, attach the provided receipts to the final doc
```

Allowed Roles: `Employee`, `Expense Approver`, `Accounts User`, and any other role that should be able to file expense claims.

Note how the description names DocTypes and fields directly. The assistant can look up metadata itself, but naming the fields removes guesswork and keeps the result predictable.

## Access And Safety

Access is granted through the **Ask ALYF User** role.

The assistant works with the permissions of the logged-in user. A user with limited access only gets limited answers and limited actions; an Administrator can do more because the Administrator can already do more in ERPNext.

Agent mode has additional guardrails:

- Every write operation requires explicit user confirmation before execution.
- Bulk writes are intentionally limited. `batch_insert` can create multiple records of the same DocType, but each row still goes through framework validation.
- Framework rules are respected. For example, submitted documents must be cancelled before they can be deleted.
- Administrators can add DocTypes to _Excluded DocTypes_ in **Ask ALYF Settings**. Document actions in Agent mode cannot change these DocTypes. This does not apply to method calls.
- Agent mode can call whitelisted methods only if _Allow Method Calls_ is enabled in **Ask ALYF Settings**. It is off by default. A method can change any record that its own checks allow, including records of _Excluded DocTypes_.

Read-only SQL is available only to Administrator and System Manager users.

## Configuration

Configure Ask ALYF in **Ask ALYF Settings**.

Common settings include:

- _Enabled_
- _System Prompt_
- _LLM Provider_
- _Base URL_ for OpenAI-compatible providers
- _API Key_
- _Chat Model_
- _Allow Agent Mode_
- _Allow Code Search_
- _Allow Method Calls_
- _Allow File Upload_
- _Allow Field Agent_
- _Excluded DocTypes_
- separate vision model settings, if document and image extraction should use a different model
- _Enable Tracing_, _LangSmith API Key_, _LangSmith Endpoint_, and _LangSmith Project_

_System Prompt_ is added on top of the built-in instructions, not instead of them. Ask ALYF already tells the assistant how to behave, which tools to use, and how to respect permissions. Put only company-specific context here, such as your company name, the language to answer in, or conventions the assistant cannot read from the data. For step-by-step procedures, write a skill instead of adding it to the system prompt, so the instructions load only when they are relevant and only for the roles that need them.

Ask ALYF chat requires the [OpenAI Responses API](https://developers.openai.com/api/reference/resources/responses). OpenAI-compatible _Base URLs_ must implement `POST /v1/responses`. Providers that support only Chat Completions are not supported for chat.

When _Enable Tracing_ is on, Ask ALYF sends traces of agent runs to [LangSmith](https://smith.langchain.com). Traces include prompts, tool calls, and answers. They go to the _LangSmith Endpoint_ and _LangSmith Project_ you set. Leave tracing off if this data must stay on your site.

## Conversation History

Conversations are stored in the **Ask ALYF Conversation** DocType, which keeps messages available across page reloads and provides an audit trail for Agent mode proposals and actions.

The coordinator rebuilds the full conversation history as native LangChain messages on each turn from the stored `messages_json` field. This keeps the source of truth in a single, user-visible DocType that respects owner-only permissions.

Old conversations are deleted after 90 days by default. The retention period can be configured per site through **Log Settings**.

## Technical Reference

Ask ALYF uses tool calls to read data, inspect metadata, navigate the Desk, render charts, and prepare document changes. Data-access tools wrap Frappe APIs such as `frappe.client`, so normal framework permissions and validations continue to apply.

### Ask Mode Tools

Data retrieval:

- `get_list` lists records with filters, fields, ordering, pagination, and `group_by` aggregation
- `get_count` counts matching records
- `get` reads one permitted document
- `get_value` reads selected field values
- `get_single_value` reads a field from a Single DocType

Schema, permissions, and UI:

- `get_meta` reads DocType metadata
- `has_permission` checks whether the current user has a permission on a document
- `get_doc_permissions` returns the evaluated permissions for a document
- `list_accessible_doctypes` lists DocTypes the current user can read or write
- `list_accessible_reports` lists reports the current user can access
- `get_report_filters` lists a permitted **Report**'s filters
- `run_report` runs a permitted **Report** with optional filters
- `translate_ui_labels` translates UI labels so answers match the user's language
- `read_skill` reads a stored **Ask ALYF Skill** the current user's roles allow

Files, printing, charts, and navigation:

- `get_print` generates a PDF print for a permitted document
- `get_file_id` resolves a **File** ID from an attachment reference
- `read_file_record` reads content from **File** records
- `extract_document_data` extracts structured data from PDF or image **File** records
- `show_chart` renders one or more **Frappe Charts** below an assistant message
- `set_route` navigates to a Desk route
- `new_doc` opens a new document form with optional defaults
- `open_prefilled_doc` opens a new unsaved document in the form view and fills it with the given field values
- `scroll_to_field` scrolls to a field on the active form

Optional tools:

- `run_read_only_sql` runs read-only SQL for Administrator and System Manager users
- `get_app_version`, `read_github_releases`, and `read_documentation_page` help answer app and documentation questions
- `search_compendium` and `read_compendium_page` are registered only when the **Compendium** app is installed. They search the docs of all installed apps and read out the pages the user may read

### Subagents

The coordinator delegates specialized work to restricted Deep Agents subagents via the built-in `task` tool. Each subagent has an explicit, minimal tool list so the parent's proposal and mutation tools are never inherited.

- `source-code-analyzer` is registered only when _Allow Code Search_ is enabled. It searches and reads installed app code through the read-only `/source/` virtual filesystem mount and returns a structured `SourceCodeAnalysisResult`.
- `document-planner` is registered only in Agent mode. It inspects metadata and documents with read-only tools and returns a `DocumentPlannerResult` that the coordinator turns into a confirmed proposal.
- A built-in `general-purpose` subagent is provided by Deep Agents for open-ended delegation.

### Todos and Virtual Filesystem

The coordinator uses Deep Agents' built-in `write_todos` planning state to track its own progress. Todos are internal scratch state and are not mapped to Frappe **ToDo** records.

The agent operates against a restricted composite virtual filesystem:

- `/workspace/` is an in-memory scratch mount backed by `StateBackend`. It is _not_ directly writable by the model: filesystem writes are denied by the harness profile (which excludes `write_file`, `edit_file`, and `execute`) and by a blanket `FilesystemPermission` deny rule on `/**`. Planning and progress tracking happen through the built-in `write_todos` tool, not through filesystem writes.
- `/source/` exposes installed app source code read-only, confined to installed app roots and gated by _Allow Code Search_.
- `/attachments/` exposes Frappe **File** documents read-only, with per-read permission checks.

Host filesystem writes, shell execution, and the built-in `write_file`/`edit_file`/`execute` tools are excluded from the model-visible tool surface.

### Agent Mode Tools

Agent mode includes the Ask mode tools plus tools that prepare confirmed actions:

- `insert` creates a document
- `batch_insert` creates multiple documents of the same DocType
- `save` updates a document
- `set_value` updates selected fields
- `submit` submits a submittable document
- `cancel` cancels a submitted document
- `amend` creates an amended copy of a cancelled document
- `delete` deletes a document when framework rules allow it
- `rename_doc` renames a document
- `attach_file` attaches a **File** to a document
- `run_whitelisted_method` calls an accessible `@frappe.whitelist()` method (pass keyword arguments as `method_kwargs`). It is registered only when _Allow Method Calls_ is enabled
- `write_skill` proposes a new **Ask ALYF Skill**, for users who may create one
- `frm_set_value` sets a field on the active form in the browser
- `frm_add_child` adds a child table row on the active form in the browser

### Request Context

Each request can include the current Desk route, active document `doctype` and `name`, list view filters, user language, user defaults, and user roles.

### Error Handling

Permission errors, validation errors, missing records, and LLM provider failures are shown as user-facing messages instead of raw tracebacks. If the assistant refers to a missing DocType or field, it can re-check metadata before retrying.

## Dependencies

- [Deep Agents](https://github.com/langchain-ai/deepagents) for agent orchestration, native messages, subagents, todos, and the virtual filesystem
- [LangChain](https://github.com/langchain-ai/langchain) and [langgraph](https://github.com/langchain-ai/langgraph) for the agent runtime
- [langchain-openai](https://github.com/langchain-ai/langchain) for the OpenAI-compatible chat model adapter
- [any-llm-sdk](https://github.com/mozilla-ai/any-llm) for LLM provider discovery and vision extraction
- [PyMuPDF](https://pymupdf.readthedocs.io/) for PDF handling

## Installation

Install this app with the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch version-16
bench install-app ask_alyf
```

## Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/ask_alyf
pre-commit install
```

Pre-commit is configured to use:

- ruff
- eslint
- prettier
- pyupgrade

### Source search

Source searches skip `node_modules`, `__pycache__`, `public/dist`, `public/frontend/assets`, and source maps.
They also honor each app's `.gitignore` files, including nested rules, without requiring Git metadata.
File discovery skips symlinks.

Search uses ripgrep (`rg`) when available, with a Python fallback for missing tools, failed commands, and incompatible regular expressions.
Both paths use the same file selection rules and limit each matching line to 300 characters.
Frappe Cloud installs ripgrep through `pyproject.toml`. On other hosts, install it with the system package manager to enable native search.

Run the optional benchmark from the bench directory against a test site with Ask ALYF installed:

```bash
ASK_ALYF_BENCHMARK_SOURCE_GREP=1 bench --site test_site run-tests \
  --module ask_alyf.ask_alyf.test_source_grep --test test_installed_app_search_timings
```

The benchmark reports file counts and search times for native search and the Python fallback. It has no timing assertions.

## CI

This app can use GitHub Actions for CI. The configured workflows are:

- CI installs this app and runs unit tests on every push to the `version-16` branch.
- Linters run [Frappe Semgrep Rules](https://github.com/frappe/semgrep-rules) and [pip-audit](https://pypi.org/project/pip-audit/) on every pull request.

## Privacy

Ask ALYF is self-hosted. The published source code does not send usage data, analytics, or chat contents to the maintainers of this project.

The app calls the LLM and related providers you configure. Text, context, and uploaded documents may be processed by those providers under their privacy policies and terms. If you enable LangSmith tracing, traces of agent runs also go to LangSmith. See [PRIVACY.md](PRIVACY.md).

## License

This project is licensed under the [GNU Affero General Public License v3.0](license.txt) (AGPL-3.0).

If you want to use Ask ALYF under different terms, for example to whitelabel or rebrand it without the AGPL's copyleft requirements, commercial licenses are available. Contact [hallo@alyf.de](mailto:hallo@alyf.de) for details.
