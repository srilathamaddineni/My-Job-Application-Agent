from .agent import JobApplicationAgent


def main():
    print("Job Application Agent")
    print("─" * 40)
    print("Paste the LinkedIn job post. When done, press Enter twice:\n")

    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)

    post = "\n".join(lines)

    if not post.strip():
        print("No post provided. Exiting.")
        return

    hiring_manager = input("\nHiring manager name (press Enter to skip): ").strip()
    agent = JobApplicationAgent()
    agent.run(post, hiring_manager)


if __name__ == "__main__":
    main()
