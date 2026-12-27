# Tests

There are 545 tests: 524 in Python and 21 in TypeScript. On 27 December 2026, 536 of them passed on Windows 11 with Python 3.13 and Node 24. Those that use the database also passed on Postgres 17. [CI](https://github.com/Moun7sh/Optioken/actions) repeats all 536 on Linux after every push, the Python ones on both databases.

**The other nine have not passed yet.** They call the real OpenAI and the real Resend. I ran the eight for OpenAI on 27 December, and all of them failed, because the account has no credit. The one for Resend has not run, because I have no valid key yet.

## Three kinds of tests

| Kind | What is real in it | Tests | Where |
|---|---|---|---|
| Unit | One part of the code on its own, such as the engine, the tiers or the settings. 185 of these check documents, for example that every price in `PRICING_SOURCES.md` equals the one in the code | 319 | `test_engine.py`, `test_workload.py`, `test_tiers.py`, `test_report.py`, `test_card.py`, `test_settings.py`, `test_docs.py`, `web/test/` |
| Integration, with prepared answers | The whole app with a real database, and in `test_browser.py` with a real Chrome. Only OpenAI and Resend are replaced: `FakeApi` in `tests/conftest.py` returns answers that were written for the test | 217 | `test_calls.py`, `test_intake.py`, `test_leads.py`, `test_alerts.py`, `test_limits.py`, `test_store.py`, `test_app.py`, `test_browser.py` |
| Live | Everything, including OpenAI and Resend | 9 | `test_live.py` |

A prepared answer shows what the app does with that answer. It does not show that OpenAI would give it, or that an email arrives. For that you need the live tests and a look into an inbox.

## How to run them

```sh
pip install -r requirements-dev.txt
pytest
```

```sh
cd web
npm ci
npm test
```

You need no keys and no internet connection, because prepared answers stand in for OpenAI and Resend. The tests in `test_browser.py` need Google Chrome. Leave them out with `pytest --ignore tests/test_browser.py`.

- One file: `pytest tests/test_engine.py`
- One test: `pytest -k test_levers_overlap_instead_of_adding_up`
- On Postgres: set `TEST_DATABASE_URL` to its address. Each test works in a schema of its own and removes it afterwards. Two tests only make sense there and are skipped on SQLite.
- With the real services: `RUN_LIVE_TESTS=1 pytest tests/test_live.py`, with your keys in the environment. It costs about a cent, and sends one email to an address that Resend keeps for tests. Without the keys, pytest skips these tests. [ENVIRONMENT_SETUP.md](ENVIRONMENT_SETUP.md#check-that-it-works) has the command for Windows.
- Linters and types: `ruff check .`, `ruff format --check .` and `mypy`, and in `web` also `npm run lint` and `npm run types`.

## The tests the brief asks for

| The brief asks for | Where to look |
|---|---|
| At least five tests on the cost engine | All of `test_engine.py`. The expected amounts were worked out by hand |
| Proof that savings are not counted twice | `test_levers_overlap_instead_of_adding_up` prices batch and caching apart and together. `test_one_request_never_gets_the_batch_and_the_cache_discount` and `test_savings_add_up_for_any_workload` (1,500 random workloads) cover the rest |
| At least two tests on validating the AI's answer | All of `test_intake.py`. Start with `test_an_answer_outside_the_schema_is_thrown_away` and `test_words_that_are_not_in_the_text_do_not_count_as_evidence` |

## Difficult workloads

| Case | Where to look |
|---|---|
| Nothing to pay, or less than a cent | `test_nothing_to_pay_means_nothing_to_save`, `test_a_workload_worth_less_than_a_cent_still_gets_a_report` |
| Already efficient, or no cheaper model that is good enough | `test_the_offer_fits_the_savings`, `test_a_small_model_is_never_upgraded_and_called_a_saving` |
| Savings under $50 and over $1,000 a month | `test_the_offer_fits_the_savings` |
| No repeated text, or requests too far apart to find it in the cache | `test_caching_needs_the_minimum_prefix`, `test_caching_saves_nothing_when_requests_are_too_far_apart` |
| Models without a batch or cache price | `test_batch_needs_a_batch_price`, `test_caching_needs_a_lower_price_for_cached_text` |
| Several workloads at once | `test_totals_cover_every_workload`, `test_the_chart_adds_up_to_the_headline` |
| A billion requests, very long prompts, fractions | `test_very_large_and_fractional_numbers`, `test_long_prompts_move_the_whole_request_to_the_higher_price` |
| Anything else | `test_any_workload_gets_an_honest_report` builds 500 random reports |

`python -m scripts.second_opinion 12000` is not a test but a second calculation. It counts tokens where the engine mixes prices, and compares every amount. On 27 December 2026 all 97,678 amounts for 12,000 random workloads agreed. To see whether it would notice a mistake, I put three wrong numbers into the engine, one at a time. It reported each of them.

## When a service fails or somebody sends nonsense

| Case | Where to look |
|---|---|
| The AI answers as it should, and the draft becomes a report | `test_the_example_in_the_brief`, `test_a_description_becomes_a_report_once_a_person_has_checked_it` |
| Its answer is not JSON, or a field is missing or wrong | `test_a_broken_answer_leads_back_to_the_form`, `test_an_answer_outside_the_schema_is_thrown_away` |
| No OpenAI key | `test_without_a_key_nothing_is_sent`, `test_without_ai_the_page_says_so_and_the_form_still_works` |
| OpenAI is slow, busy or broken | `test_a_timeout_keeps_its_money_set_aside`, `test_a_short_problem_at_openai_goes_unnoticed`, `test_we_give_up_after_the_second_attempt`, `test_any_other_problem_is_final` |
| A description that is empty, too long or about something else | `test_a_useless_description_is_never_sent`, `test_text_without_a_workload_says_so` |
| A lead is saved, and both emails go out | `test_a_lead_is_saved_and_gets_the_report_link`, `test_meterline_hears_about_every_lead` |
| A wrong or missing email address | `test_bad_details_are_refused`, `test_an_email_address_is_required` |
| Resend fails, or has no key | `test_a_failing_email_loses_neither_the_lead_nor_the_report`, `test_without_an_email_service_the_lead_is_still_saved` |
| The same form twice, or too many forms | `test_sending_the_form_twice_makes_no_second_lead_or_email`, `test_too_many_forms_from_one_address_are_refused`, `test_nobody_can_be_flooded_with_email` |
| HTML or line breaks in what somebody types | `test_what_a_visitor_types_stays_text` |
| A key or a visitor's text in the log | `test_no_error_repeats_the_key`, `test_the_log_names_the_problem_and_never_the_description` |
| The database is down | `test_a_database_failure_is_explained` |

## What has not been tested

- **The real AI model.** Eight descriptions with known answers are ready, in `test_live.py`. OpenAI has refused them so far, because the account has no credit. `python -m scripts.try_intake https://optioken.vercel.app` sends the same eight through the live site.
- **A real usage export.** The columns come from other tools' sample files, because neither OpenAI nor Anthropic documents them. Open one of your own on the home page.
- **Real email.** On 27 December, the live site tried to send a report to Resend's test address, and Resend refused the key (error 401). Whether an email arrives, you only see in your own inbox: leave your address on a report of the deployed app.
- **The live site.** `python -m scripts.check_live https://optioken.vercel.app` saves a report there, compares its numbers with this code and checks the protections. On 27 December 2026, after the last change to the app, eight of its ten checks passed. The other two fail until the site has its OpenAI and Resend keys. A script also used the site in a real browser that day: a form with two workloads, a reload, the report, the same report in a second browser, its link preview, and screens down to 320 pixels. On 26 December it had sent the contact form and imported a usage file as well, and the hourly limit held when that visitor faked their network address.
- **Accessibility rules.** I ran axe by hand on 18 page states, such as open dialogs, error messages, an imported file and the blog widget, in light and dark mode. It found no violations.

## Lighthouse on the live site

Measured on https://optioken.vercel.app with Lighthouse 13.9.1 for mobile: five times per page on 26 December 2026 and five times on 27 December. The last two came after the final change to the app.

| Page | Performance, 26 December | Performance, 27 December | Accessibility | Best practices |
|---|---|---|---|---|
| Home page | 93 to 100 | 99 to 100 | 100 | 100 |
| Example report | 99 to 100 | 100 | 100 | 100 |
| A saved report | 99 to 100 | not measured again | 100 | 100 |
| The brief asks for | 85 | 85 | 90 | 90 |

## Every test

### tests/test_engine.py (38)

The cost engine, checked against sums worked out by hand.

- `test_current_cost_is_volume_times_list_price`
- `test_openai_bills_new_text_as_cache_writes_by_default`
- `test_long_prompts_move_the_whole_request_to_the_higher_price`
- `test_deepseek_averages_peak_and_off_peak_hours`
- `test_batch_halves_only_the_requests_that_can_wait`
- `test_batch_already_in_use_is_part_of_the_current_cost`
- `test_batch_needs_a_batch_price`
- `test_caching_pays_the_read_price_on_hits_and_the_write_price_on_misses`
- `test_caching_needs_the_minimum_prefix`
- `test_caching_needs_a_lower_price_for_cached_text`
- `test_caching_saves_nothing_when_requests_are_too_far_apart`
- `test_hit_rate_follows_the_gap_between_requests`
- `test_work_that_can_all_wait_leaves_nothing_for_the_cache`
- `test_automatic_caching_is_not_sold_as_a_saving`
- `test_gemini_4_always_reprocesses_the_end_of_the_prompt`
- `test_one_request_never_gets_the_batch_and_the_cache_discount`
- `test_levers_overlap_instead_of_adding_up`
- `test_savings_add_up_for_any_workload`
- `test_recommendation_is_the_cheapest_model_that_meets_the_requirement`
- `test_a_small_model_is_never_upgraded_and_called_a_saving`
- `test_older_and_preview_models_are_never_recommended`
- `test_a_near_tie_stays_with_the_current_provider`
- `test_a_near_tie_that_saves_too_little_gives_way_to_the_cheapest`
- `test_a_move_must_save_at_least_a_cent`
- `test_moving_to_a_current_claude_model_counts_its_extra_tokens`
- `test_a_new_model_needs_room_for_long_prompts`
- `test_only_allowed_providers_are_recommended`
- `test_options_leave_out_a_kept_model_that_we_could_not_recommend`
- `test_routing_sends_30_percent_to_the_small_model`
- `test_routing_is_offered_but_not_counted_without_permission`
- `test_routing_is_only_claimed_where_it_was_tested` (6 cases)
- `test_nothing_to_pay_means_nothing_to_save`
- `test_very_large_and_fractional_numbers`

### tests/test_workload.py (17)

What the app accepts as a workload, and what it refuses.

- `test_a_wrong_value_is_refused` (12 cases)
- `test_a_missing_field_is_refused`
- `test_a_report_covers_one_to_eight_workloads` (2 cases)
- `test_a_request_must_fit_the_model`
- `test_every_provider_is_allowed_unless_the_user_says_otherwise`

### tests/test_tiers.py (8)

Quality tiers come from published scores.

- `test_every_provider_offers_a_large_and_a_small_model`
- `test_every_task_has_a_frontier_a_middle_and_a_basic_model_to_recommend`
- `test_known_placements`
- `test_frontier_means_close_to_the_best_model`
- `test_code_bars_follow_the_best_score`
- `test_a_placement_without_a_score_is_marked_as_judgement`
- `test_a_successor_never_ranks_below_the_model_it_replaces`
- `test_models_are_compared_on_a_test_both_have_taken`

### tests/test_report.py (19)

Totals and explanations shown on the report page.

- `test_totals_cover_every_workload`
- `test_the_chart_adds_up_to_the_headline`
- `test_a_commitment_takes_20_percent_off_what_is_left_and_stays_out_of_the_total`
- `test_an_empty_bill_has_no_percentage`
- `test_the_reason_is_one_sentence_with_evidence`
- `test_a_workload_worth_less_than_a_cent_still_gets_a_report` (2 cases)
- `test_moving_off_a_model_that_misses_the_bar_says_so`
- `test_a_bill_that_is_not_zero_is_never_100_percent_less`
- `test_top_options_carry_price_tier_and_trade_off`
- `test_every_lever_says_what_to_do_or_why_it_saves_nothing`
- `test_routing_says_when_the_helper_misses_the_bar_on_its_own`
- `test_a_price_that_is_about_to_change_is_explained`
- `test_a_model_that_is_being_shut_down_gets_a_warning`
- `test_a_real_drop_in_quality_gets_a_warning`
- `test_every_new_model_comes_with_the_advice_to_try_it_first`
- `test_a_model_below_the_bar_shows_what_the_upgrade_costs`
- `test_any_workload_gets_an_honest_report`
- `test_a_saved_report_reads_back_the_same`

### tests/test_docs.py (185)

The documents: complete, as long as the brief asks, and in step with the code.

- `test_the_price_in_the_engine_is_the_one_we_sourced` (52 cases)
- `test_no_source_is_listed_for_a_model_we_do_not_use`
- `test_the_tier_table_matches_the_engine` (52 cases)
- `test_every_score_has_a_source` (52 cases)
- `test_every_required_document_exists_and_its_links_work` (15 cases)
- `test_every_link_between_the_documents_works`
- `test_a_document_is_as_long_as_the_brief_asks` (3 cases)
- `test_the_retro_answers_five_questions_in_150_to_400_words`
- `test_a_conversation_that_is_filled_in_has_150_to_300_words`
- `test_the_build_log_has_one_entry_for_each_day`
- `test_the_landing_copy_is_the_text_on_the_home_page`
- `test_the_prompt_page_shows_what_we_send`
- `test_the_worked_example_is_what_the_engine_calculates`
- `test_the_readme_and_the_setup_guide_explain_every_setting`
- `test_every_test_is_listed`
- `test_the_queries_in_the_metrics_page_work`

### tests/test_card.py (8)

The picture people see when a link is shared, and the chart on the report.

- `test_every_result_fits_on_its_card` (5 cases)
- `test_the_card_shows_the_savings`
- `test_the_bars_lead_from_the_old_bill_to_the_new_one`
- `test_an_empty_bill_has_no_chart`

### tests/test_settings.py (23)

Settings that people paste by hand, often with a mistake in them.

- `test_a_correct_setup_has_no_problems`
- `test_nothing_has_to_be_set`
- `test_spaces_and_line_breaks_around_a_value_are_cut_off`
- `test_a_value_that_cannot_be_right_counts_as_missing` (11 cases)
- `test_a_broken_database_address_is_not_replaced_by_a_file` (7 cases)
- `test_a_missing_partner_is_pointed_out`
- `test_vercel_needs_a_database`

### tests/test_calls.py (31)

Calls to OpenAI and Resend: when the app asks again, and what it may write in the log.

- `test_a_problem_that_may_pass_gets_a_second_attempt` (7 cases)
- `test_any_other_problem_is_final` (11 cases)
- `test_we_give_up_after_the_second_attempt`
- `test_the_service_decides_how_long_we_wait` (4 cases)
- `test_a_slow_failure_leaves_no_time_for_a_second_attempt`
- `test_a_timeout_can_be_told_apart`
- `test_no_error_repeats_the_key` (6 cases)

### tests/test_store.py (9)

Saving reports and leads. Runs on SQLite, and on Postgres in CI.

- `test_a_report_is_saved_and_found_again`
- `test_sending_the_same_request_twice_saves_one_report`
- `test_a_report_remembers_the_report_that_led_to_it`
- `test_a_lead_is_saved_once_per_report_and_only_gains_details`
- `test_a_deleted_lead_is_gone`
- `test_a_lead_needs_a_saved_report`
- `test_a_refused_query_is_a_store_error`
- `test_an_unreachable_database_is_a_store_error`
- `test_a_server_can_start_while_a_backup_reads_the_tables`

### tests/test_limits.py (17)

Rate limits and the daily AI budget.

- `test_a_counter_stops_at_its_limit`
- `test_an_amount_that_does_not_fit_is_refused_and_not_counted`
- `test_giving_back_makes_room`
- `test_a_new_hour_starts_from_zero_and_clears_old_counters`
- `test_simultaneous_requests_cannot_pass_the_limit`
- `test_a_visitor_cannot_pretend_to_be_someone_else` (8 cases)
- `test_vercel_counts_as_one_proxy`
- `test_each_visitor_has_an_hourly_limit`
- `test_every_spelling_of_an_address_is_one_inbox`
- `test_counters_do_not_contain_the_address`

### tests/test_intake.py (50)

Checks on what the AI returns. Prepared answers stand in for the AI, so these tests show what the app does with an answer, and not that the AI gives a good one.

- `test_the_example_in_the_brief`
- `test_words_that_are_not_in_the_text_do_not_count_as_evidence`
- `test_a_number_the_quote_does_not_contain_is_a_guess`
- `test_a_period_the_quote_does_not_state_is_a_guess` (2 cases)
- `test_an_exact_model_name_is_a_fact_and_a_family_is_a_guess`
- `test_gaps_that_only_the_user_can_fill_stay_empty`
- `test_an_answer_outside_the_schema_is_thrown_away` (11 cases)
- `test_a_broken_answer_leads_back_to_the_form` (13 cases)
- `test_a_short_problem_at_openai_goes_unnoticed` (2 cases)
- `test_the_message_says_whether_trying_again_can_help` (6 cases)
- `test_the_log_names_the_problem_and_never_the_description`
- `test_a_refusal_leads_back_to_the_form`
- `test_text_without_a_workload_says_so`
- `test_without_a_key_nothing_is_sent`
- `test_a_timeout_keeps_its_money_set_aside`
- `test_every_failed_attempt_counts_as_the_most_it_can_cost`
- `test_only_the_real_cost_stays_on_the_budget`
- `test_a_wrong_token_count_never_frees_up_budget`
- `test_a_day_of_abuse_stays_under_five_dollars`
- `test_the_request_is_private_and_bounded`
- `test_the_schema_is_strict_all_the_way_down`

### tests/test_leads.py (35)

The contact form on a report: what is saved, what is emailed, and what stays private.

- `test_a_lead_is_saved_and_gets_the_report_link`
- `test_the_email_says_what_happens_next`
- `test_a_failing_email_loses_neither_the_lead_nor_the_report` (4 cases)
- `test_without_an_email_service_the_lead_is_still_saved`
- `test_sending_the_form_twice_makes_no_second_lead_or_email`
- `test_price_alerts_are_only_promised_while_they_run`
- `test_meterline_hears_about_every_lead` (2 cases)
- `test_a_failing_notification_changes_nothing_for_the_visitor`
- `test_a_second_form_repeats_or_completes_what_meterline_knows`
- `test_what_a_visitor_types_stays_text`
- `test_too_many_forms_from_one_address_are_refused`
- `test_a_bot_that_fills_in_the_hidden_field_is_ignored`
- `test_bad_details_are_refused` (13 cases)
- `test_an_email_address_is_required`
- `test_nobody_can_be_flooded_with_email`
- `test_what_a_visitor_types_is_never_emailed_to_someone_else`
- `test_a_lead_needs_a_real_report` (2 cases)
- `test_people_can_delete_their_details`

### tests/test_alerts.py (7)

The daily job that tells people when prices drop for their stack.

- `test_a_price_drop_is_announced_once`
- `test_no_news_is_no_email` (3 cases)
- `test_an_alert_that_fails_is_sent_the_next_day`
- `test_a_report_we_can_no_longer_price_does_not_stop_the_others`
- `test_only_the_scheduler_can_start_the_job`

### tests/test_app.py (49)

The web server: pages, link previews, privacy, bad input and failures.

- `test_the_calculator_offers_every_model`
- `test_a_report_shows_models_volumes_and_savings`
- `test_a_bill_that_differs_from_the_list_price_is_explained`
- `test_a_move_is_a_step_to_take_even_when_it_saves_nothing`
- `test_a_public_report_never_shows_who_made_it`
- `test_link_previews_carry_the_savings`
- `test_only_the_short_version_may_appear_on_other_websites`
- `test_link_checkers_may_ask_without_a_body`
- `test_the_example_needs_no_database`
- `test_the_offer_fits_the_savings` (5 cases)
- `test_the_same_form_sent_twice_makes_one_report`
- `test_a_report_knows_which_report_led_to_it`
- `test_bad_input_gets_a_helpful_sentence` (7 cases)
- `test_broken_requests_are_refused` (7 cases)
- `test_another_website_cannot_submit_our_forms`
- `test_long_requests_are_cut_off`
- `test_too_many_reports_from_one_address_are_refused`
- `test_the_calculator_works_while_ai_is_off`
- `test_the_home_page_says_when_ai_is_off`
- `test_a_useless_description_is_never_sent` (7 cases)
- `test_a_description_becomes_a_report_once_a_person_has_checked_it`
- `test_people_get_a_page_and_scripts_get_json`
- `test_a_database_failure_is_explained`
- `test_an_unexpected_error_does_not_show_its_details`
- `test_vercel_is_told_how_to_run_the_app`
- `test_every_answer_has_security_headers`
- `test_pages_need_nothing_the_policy_forbids`

### tests/test_browser.py (19)

The whole journey in a real browser. Needs Google Chrome.

- `test_from_the_form_to_a_report_someone_else_opens`
- `test_going_back_and_calculating_again_makes_the_same_report`
- `test_a_report_can_be_shown_in_a_blog_post`
- `test_leaving_an_email_address`
- `test_an_ai_draft_waits_for_the_user`
- `test_without_ai_the_page_says_so_and_the_form_still_works`
- `test_when_ai_fails_nothing_is_lost_and_people_can_try_again`
- `test_a_usage_export_fills_in_the_form_and_stays_in_the_browser`
- `test_a_claude_export_waits_for_the_number_of_requests`
- `test_impossible_values_never_reach_the_server`
- `test_scenarios_can_be_saved_compared_and_restored`
- `test_a_model_can_be_picked_from_the_catalogue`
- `test_a_visitor_can_start_from_someone_elses_stack`
- `test_a_report_can_be_downloaded`
- `test_a_printed_report_leaves_out_the_forms`
- `test_dark_mode_is_remembered`
- `test_no_page_scrolls_sideways` (3 cases)

### tests/test_live.py (9)

Tests with the real OpenAI and Resend. They only run when someone asks for them.

- `test_the_real_model_fills_in_the_form` (8 cases)
- `test_resend_accepts_a_real_report`

### web/test/draft.test.ts (8)

What the calculator does with a saved or example workload, before it is sent.

- `a saved draft comes back unchanged`
- `drafts from older versions named models instead of using their id`
- `values we cannot use become empty, never a wrong number`
- `something that is not a draft at all is survivable`
- `every value of the example is marked as ours`
- `our notes about a draft are not sent to the server`
- `totals add up requests, tokens and list prices`
- `there is no total while a value is missing`

### web/test/usage.test.ts (9)

Reading the usage CSV of an OpenAI or Claude console. The files are made up.

- `an OpenAI export becomes one workload per model, with batch jobs apart`
- `what an export cannot know is marked as our guess`
- `part of a month is scaled up, and a longer file down`
- `a Claude export has no request count, so tokens wait for the user's number`
- `models we have no price for are named, with their share of the tokens`
- `the most expensive workloads are kept when a file has too many`
- `quotes, a byte order mark and Windows line ends are read correctly`
- `a file without dates counts as one month, and says so`
- `a file we cannot use says what to do instead`

### web/test/format.test.ts (4)

How numbers look, and the CSV download.

- `money shows cents only for small amounts`
- `list prices keep every decimal that matters`
- `large counts are shortened`
- `a report exports one line per workload, with a column per lever`
