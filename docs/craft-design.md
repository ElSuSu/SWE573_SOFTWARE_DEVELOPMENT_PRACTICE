# Craft use cases and diagrams

## Use case diagram

```mermaid
flowchart LR
    Contributor["Contributor"] --> Manage(["Create or edit craft"])
    Contributor --> Publish(["Publish draft"])
    Manage -.->|optional| Parts(["Describe components"])
    Manage -.->|optional| Photo(["Record photographed location"])
    Visitor["Visitor"] --> View(["View published craft"])
    Visitor --> Search(["Search crafts"])
```

## UC-01 Create or edit a craft

**Actor** Registered contributor. Editing requires ownership.

1. In Identity and location, upload a photograph, enter the name, select a Product Type, enter where the photo was taken, and select a cultural origin or mark it unverified. These fields are required to publish through the editor. A draft can be saved before they are complete. In Describe the craft, choose to describe the whole object or its named parts.
2. Enter the name, story and required selections. Optionally add named components from suggestions or enter a custom name. Assign materials, techniques, production steps and applicable attributes to the craft or its components.
3. Select the cultural origin or mark it unverified. Optionally enter where the photo was taken.
4. Save partial progress as a private draft, or complete the required fields and publish. FastAPI checks the request and saves the craft and its selections in a transaction.

**Alternatives** A craft can have zero components. Missing required choices, duplicate component names and choices from another type prevent saving. When an owner reopens the record, the form loads its components and their saved choices.

**Result** A draft remains private. A published craft shows its components and photographed location in the public detail view.

## UC-02 Browse a published craft

**Actor** Any visitor.

1. Search or browse Explore and open a published record.
2. Read either the whole-craft description or the named part descriptions assembled on the same craft page. The detail page shows cultural origin and photographed location separately when present.
3. Text search can match component names and selections. Material and technique filters also check component choices. The Origin filter matches cultural origin.

## Data flow

```mermaid
flowchart LR
    Form["React craft form"] -->|Selected type| Options["Load type options"]
    Form -->|Photo file| Upload["Validate and store upload"]
    Form -->|Craft and component data| Save["Validate and save craft"]
    DB[("Neon PostgreSQL")] -->|Attributes and choices| Options
    Options -->|Form options| Form
    Upload -->|Image bytes| DB
    Upload -->|Image URL| Form
    Save -->|Craft and selections| DB
    Save -->|Record ID and state| Form
```

## Craft state chart

```mermaid
stateDiagram-v2
    [*] --> Draft: Save as Draft
    [*] --> Published: Publish
    Draft --> Draft: Save edits
    Draft --> Published: Publish with complete fields
    Published --> Published: Publish edits
    Draft --> SoftDeleted: Confirm delete
    Published --> SoftDeleted: Confirm delete
```

Adding a component changes the contents of a craft. Its state changes when the contributor saves, publishes or deletes it.

## Catalog changes

| What a new example needs | How to handle it |
|---|---|
| Existing type and fields | Add a catalog record. |
| Missing selectable value | Use Other / Add New within the correct type and attribute. |
| Reusable object type, attribute or part suggestion | Extend the catalog definitions when the existing type cannot describe the object well. |
| A new action or validation rule | Add a requirement with an example. Update the affected use case, model and test. |

Start with the photographed chess set. Record Board and Pieces under one Chess Set entry. Use Photographed At for the Khazrati Imam Complex and mark the origin unverified unless a source establishes it.

[Requirements](requirements.md) · [Data model](data-model.md) · [FR-26 issue](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/47)
