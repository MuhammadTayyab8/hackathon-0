# Constitution – FTE Coding Rules

## 1. Implementation Quality

* We have using qwen code instead of claude code as a brain
* All implemented functionality **must be fully working and logically correct**.
* Do **not leave broken, incomplete, or placeholder implementations**.
* Ensure the feature works **end-to-end before moving to the next tier**.

## 2. Tier Documentation

After completing each tier, you **must create documentation** inside the `/docs` directory.

For every tier `<tier_name>`, create:

```
/docs/<tier_name>/whatsintier.md
/docs/<tier_name>/test.md
```

### `whatsintier.md`

This document should include:

* A list of **all files implemented in the tier**
* The **purpose of each file**
* How the files **connect within the tier**

### `test.md`

This document should include:

* **Step-by-step instructions** to test the tier
* Testing should be **end-to-end friendly**
* Include:

  * Setup steps
  * Execution steps
  * Expected results

## 3. Debugging Policy

If a logical or technical issue occurs:

1. Attempt to resolve it **up to 3 iterations**.
2. If the issue persists after 3 attempts:

   * Use **MCOP server `context7`**
   * Retrieve **relevant library or framework context**
   * Use the retrieved context to solve the problem.

## 4. Development Principles

* Maintain **clean, maintainable code**.
* Keep implementations **modular and structured by tier**.
* Ensure documentation and code remain **synchronized**.

---

## 5. File Structure
* Instead of making too many files in root directory its prefer to make a folder and orgnize them
* All files and docs should be orgnaize.