import java.io.*;
import java.util.*;

public class Task1 {

    // ================= TIME & MEMORY =================

    // Converts nanoseconds into milliseconds.
    public static double timeMs(long start, long end) {
        return (end - start) / 1000000.0;
    }

    // Returns the currently used JVM heap memory in KB.
    public static long currentMemory() {
        Runtime rt = Runtime.getRuntime();
        return (rt.totalMemory() - rt.freeMemory()) / 1024;
    }


    // ================= CLEAN TEXT =================

    // Converts text into lowercase and removes special characters.
    public static String clean(String text) {

        if (text == null) return "";

        return text.toLowerCase()
                .replaceAll("[^a-zA-Z ]", "")
                .replaceAll("\\s+", " ")
                .trim();
    }


    // ================= TASK 1 =================

    // Builds a frequency map to count how many times each word appears.
    public static seperateChaining buildFrequencyMap(ArrayList<String> book) {

        seperateChaining freq = new seperateChaining();

        // Traverses all words in the book.
        for (int i = 0; i < book.size(); i++) {

            String word = book.get(i);

            // Gets the current frequency of the word.
            Integer c = (Integer) freq.get(word);

            // Adds 1 if the word already exists; otherwise starts from 1.
            freq.put(word, c == null ? 1 : c + 1);
        }

        return freq;
    }


    // Prints the N most frequently occurring words.
    public static void printTopN(seperateChaining freq,
                                 ArrayList<String> words, int n) {

        // Checks whether words are available.
        if (words.isEmpty() || n <= 0) {
            System.out.println("No words available");
            return;
        }

        // Tracks which words have already been printed.
        boolean[] used = new boolean[words.size()];

        // Prevents requesting more words than available.
        n = Math.min(n, words.size());

        // Repeats the process to find the top N words.
        for (int r = 0; r < n; r++) {

            int best = -1, count = -1;

            // Checks every unique word to find the highest frequency.
            for (int i = 0; i < words.size(); i++) {

                int c = (Integer) freq.get(words.get(i));

                // Selects the word with the highest unused frequency.
                if (!used[i] && c > count) {
                    count = c;
                    best = i;
                }
            }

            // Marks the selected word as already printed.
            used[best] = true;

            // Displays the word and its frequency.
            System.out.println(words.get(best) + " : " + count);
        }
    }


    // ================= TASK 2 =================

    // Adds a neighbouring word and updates its occurrence count.
    public static void addNeighbour(seperateChaining map,
                                    String word, String neighbour) {

        // Gets the inner map containing neighbours of this word.
        seperateChaining inner =
                (seperateChaining) map.get(word);

        // Creates a new inner map if this word does not exist.
        if (inner == null) {
            inner = new seperateChaining();
            map.put(word, inner);
        }

        // Gets the current frequency of the neighbour.
        Integer c = (Integer) inner.get(neighbour);

        // Increases the neighbour's frequency or initializes it to 1.
        inner.put(neighbour, c == null ? 1 : c + 1);
    }


    // Builds maps of previous and next words for every word.
    public static void buildNeighbourMaps(ArrayList<String> book,
                                          seperateChaining nextMap,
                                          seperateChaining prevMap) {

        // Traverses the book and compares each word with the next word.
        for (int i = 0; i < book.size() - 1; i++) {

            String current = book.get(i);
            String next = book.get(i + 1);

            // Stores the next word of the current word.
            addNeighbour(nextMap, current, next);

            // Stores the previous word of the next word.
            addNeighbour(prevMap, next, current);
        }
    }

    
    // Displays all neighbours and their frequencies.
    public static void printNeighbours(String label,
                                       seperateChaining inner) {

        System.out.println(label);

        // Handles the case when no neighbours are available.
        if (inner == null) {
            System.out.println("No neighbours found");
            return;
        }

        // Gets all keys from the inner hash table.
        Object[] keys = inner.keys();

        // Traverses all neighbour keys.
        for (int i = 0; i < keys.length; i++) {

            if (keys[i] != null) {

                // Prints each neighbour and its frequency.
                System.out.println(keys[i] + " : " + inner.get(keys[i]));
            }
        }
    }


    // Retrieves and displays previous and next neighbours of a word.
    public static void getNeighbors(String word,
                                    seperateChaining nextMap,
                                    seperateChaining prevMap) {

        System.out.println("Neighbors of " + word);

        // Displays words that appeared before the given word.
        printNeighbours("Previous words:",
                (seperateChaining) prevMap.get(word));

        // Displays words that appeared after the given word.
        printNeighbours("Next words:",
                (seperateChaining) nextMap.get(word));
    }


    // ================= TASK 3 =================

    // Performs linear prefix search by checking every unique word.
    // public static int linearPrefix(ArrayList<String> words,
    //                                String prefix) {

    //     int count = 0;

    //     // Traverses all unique words.
    //     for (int i = 0; i < words.size(); i++) {

    //         // Checks whether the current word starts with the prefix.
    //         if (words.get(i).startsWith(prefix)) {
    //             count++;
    //         }
    //     }

    //     return count;
    // }
    // Performs linear prefix search and collects all matching words.
public static ArrayList<String> linearPrefix(ArrayList<String> words,
                                             String prefix) {

    ArrayList<String> result = new ArrayList<>();

    // Traverses all unique words.
    for (int i = 0; i < words.size(); i++) {

        // Adds the word to the list if it starts with the prefix.
        if (words.get(i).startsWith(prefix)) {
            result.add(words.get(i));
        }
    }

    return result;
}


    // ================= MAIN =================

    public static void main(String[] args) {

        // Name of the text file containing the book.
        String read = "the.txt";

        // Stores all cleaned words from the book.
        ArrayList<String> book = new ArrayList<>();


        // ================= PARSING =================

        // Records memory and start time before parsing.
        long m1 = currentMemory();
        long t1 = System.nanoTime();

        // Opens the text file using BufferedReader.
        try (BufferedReader br =
                     new BufferedReader(new FileReader(read))) {

            String line;

            // Reads the file one line at a time.
            while ((line = br.readLine()) != null) {

                // Cleans the current line.
                String text = clean(line);

                if (!text.isEmpty()) {

                    // Splits the cleaned line into individual words.
                    String[] words = text.split(" ");

                    // Stores every word in the ArrayList.
                    for (int i = 0; i < words.length; i++) {
                        book.add(words[i]);
                    }
                }
            }

            System.out.println("Book successfully stored");

        } catch (IOException e) {

            // Displays an error if the file cannot be read.
            System.out.println("ERROR: " + e.getMessage());
            return;
        }

        // Records parsing end time and memory.
        long t2 = System.nanoTime();
        long m2 = currentMemory();

        // Displays total words, parsing time and memory difference.
        System.out.println("\nTotal words: " + book.size());
        System.out.println("Parsing time: " + timeMs(t1, t2) + " ms");
        System.out.println("Parsing memory: " + (m2 - m1) + " KB");


        // ================= TASK 1 =================

        // Records starting memory and time for Task 1.
        long m3 = currentMemory();
        long t3 = System.nanoTime();

        // Builds the frequency map for all words.
        seperateChaining freq = buildFrequencyMap(book);

        // Gets all unique word keys from the frequency map.
        Object[] keys = freq.keys();

        // Stores unique words in an ArrayList.
        ArrayList<String> uniqueWords = new ArrayList<>();

        // Copies non-null keys into the unique words list.
        for (int i = 0; i < keys.length; i++) {
            if (keys[i] != null) {
                uniqueWords.add((String) keys[i]);
            }
        }

        // Records Task 1 ending time and memory.
        long t4 = System.nanoTime();
        long m4 = currentMemory();

        System.out.println("\nTASK 1");

        // Displays the number of unique words.
        System.out.println("Unique words: " + freq.size());

        // Displays the ten most frequent words.
        System.out.println("Top 10 frequent words:");

        printTopN(freq, uniqueWords, 10);

        // Displays Task 1 execution time and memory difference.
        System.out.println("Time: " + timeMs(t3, t4) + " ms");
        System.out.println("Memory: " + (m4 - m3) + " KB");


        // ================= TASK 2 =================

        // Records starting memory and time for Task 2.
        long m5 = currentMemory();
        long t5 = System.nanoTime();

        // Creates separate maps for next and previous neighbours.
        seperateChaining nextMap = new seperateChaining();
        seperateChaining prevMap = new seperateChaining();

        // Builds both neighbour maps by traversing the book.
        buildNeighbourMaps(book, nextMap, prevMap);

        // Records Task 2 ending time and memory.
        long t6 = System.nanoTime();
        long m6 = currentMemory();

        System.out.println("\nTASK 2");

        // Displays previous and next neighbours of "mother".
        getNeighbors("mother", nextMap, prevMap);

        // Displays Task 2 execution time and memory difference.
        System.out.println("Time: " + timeMs(t5, t6) + " ms");
        System.out.println("Memory: " + (m6 - m5) + " KB");


        // ================= TASK 3 =================
trie suffixTrie = new trie();

ArrayList<String> reverseWords = new ArrayList<>();

for (int i = 0; i < uniqueWords.size(); i++) {

    String word = uniqueWords.get(i);
    String reverse = "";

    for (int j = word.length() - 1; j >= 0; j--) {
        reverse += word.charAt(j);
    }

    reverseWords.add(reverse);
}

suffixTrie.insert(reverseWords);
System.out.println(suffixTrie.getwordswithprefix("reh"));
ArrayList<String> result = suffixTrie.getwordswithprefix("reh");

for (int i = 0; i < result.size(); i++) {

    String word = result.get(i);
    String reverse = "";

    for (int j = word.length() - 1; j >= 0; j--) {
        reverse += word.charAt(j);
    }

    System.out.println(reverse);
}
        // Creates a Trie data structure.
        trie t = new trie();

        // Inserts all unique words into the Trie.
        t.insert(uniqueWords);

        System.out.println("\nTASK 3");

        // Searches for an exact word in the Trie.
        System.out.println("Search: " + t.search("mother"));

        // Retrieves all words starting with the prefix "mo".
        System.out.println("Prefix: " + t.getwordswithprefix("mo"));

        // Number of times each search will be repeated for benchmarking.
        int runs = 1000;

        // Records start time for Trie prefix search.
        long a = System.nanoTime();

        // Repeats Trie prefix search 1000 times.
        for (int i = 0; i < runs; i++) {
            t.getwordswithprefix("mo");
        }

        // Records the end time of Trie search.
        long b = System.nanoTime();

        // Repeats linear prefix search 1000 times.
        for (int i = 0; i < runs; i++) {
            linearPrefix(uniqueWords, "mo");
        }

        // Records the end time of linear search.
        long c = System.nanoTime();

        // Displays execution time of both prefix search methods.
        System.out.println("Trie time: " + timeMs(a, b) + " ms");
        System.out.println("Linear time: " + timeMs(b, c) + " ms");


        // ================= TASK 3 MEMORY =================

        // Measures additional memory during repeated Trie searches.
        long tm1 = currentMemory();

        for (int i = 0; i < runs; i++) {
            t.getwordswithprefix("mo");
        }

        long tm2 = currentMemory();

        // Measures additional memory during repeated linear searches.
        long lm1 = currentMemory();

        for (int i = 0; i < runs; i++) {
            linearPrefix(uniqueWords, "mo");
        }

        long lm2 = currentMemory();

        // Displays approximate memory differences.
        System.out.println("Trie memory: " + (tm2 - tm1) + " KB");
        System.out.println("Linear memory: " + (lm2 - lm1) + " KB");


        // ================= TASK 4 =================

        // Creates an Inverted Index object.
        InvertedIndex ii = new InvertedIndex();

        // Records starting memory and time for index construction.
        long m7 = currentMemory();
        long d = System.nanoTime();

        // Builds the inverted index using all book words.
        ii.buildIndex(book);

        // Records ending time and memory for index construction.
        long e = System.nanoTime();
        long m8 = currentMemory();

        System.out.println("\nTASK 4");

        // Displays index construction time and memory difference.
        System.out.println("Index build time: " + timeMs(d, e) + " ms");
        System.out.println("Index memory: " + (m8 - m7) + " KB");

        // Word and page range used for searching.
        String word = "mother";
        int startPage = 3;
        int endPage = 8;

        // Checks whether the word exists within the given page range.
        System.out.println("Page range search: " +
                ii.searchInPageRange(word, startPage, endPage));


        // ================= TASK 4 TIME COMPARISON =================

        // Records start time for indexed page range search.
        long x1 = System.nanoTime();

        // Repeats indexed search 1000 times.
        for (int i = 0; i < runs; i++) {
            ii.searchInPageRange(word, startPage, endPage);
        }

        // Records the end time of indexed search.
        long x2 = System.nanoTime();

        // Repeats raw text search 1000 times.
        for (int i = 0; i < runs; i++) {
            ii.rawSearchInPageRange(book, word, startPage, endPage);
        }

        // Records the end time of raw search.
        long x3 = System.nanoTime();

        // Displays execution time of both search methods.
        System.out.println("Index lookup: " + timeMs(x1, x2) + " ms");
        System.out.println("Raw search: " + timeMs(x2, x3) + " ms");


        // ================= TASK 4 MEMORY COMPARISON =================

        // Measures additional memory during indexed searches.
        long im1 = currentMemory();

        for (int i = 0; i < runs; i++) {
            ii.searchInPageRange(word, startPage, endPage);
        }

        long im2 = currentMemory();

        // Measures additional memory during raw text searches.
        long rm1 = currentMemory();

        for (int i = 0; i < runs; i++) {
            ii.rawSearchInPageRange(book, word, startPage, endPage);
        }

        long rm2 = currentMemory();

        // Displays approximate memory differences.
        System.out.println("Index memory: " + (im2 - im1) + " KB");
        System.out.println("Raw memory: " + (rm2 - rm1) + " KB");

        System.out.println("\nAll tasks completed.");
    }
}


// =================================================
// TASK 4: INVERTED INDEX
// =================================================

class InvertedIndex {

    // Stores each word as a key and its page list as the value.
    seperateChaining index = new seperateChaining();

    // Defines how many words are considered one page.
    int WORDS_PER_PAGE = 300;


    // Builds the inverted index by storing page numbers for each word.
    public void buildIndex(ArrayList<String> book) {

        // Traverses all words in the book.
        for (int i = 0; i < book.size(); i++) {

            String word = book.get(i);

            // Calculates the page number of the current word.
            int page = i / WORDS_PER_PAGE + 1;

            // Creates a new page list if the word is not already indexed.
            if (index.get(word) == null) {
                index.put(word, new ArrayList<Integer>());
            }

            // Retrieves the page list associated with this word.
            ArrayList<Integer> pages =
                    (ArrayList<Integer>) index.get(word);

            // Adds the page only if it is not already the last stored page.
            if (pages.isEmpty() ||
                    pages.get(pages.size() - 1) != page) {

                pages.add(page);
            }
        }
    }


    // ================= BINARY SEARCH =================

    // Finds the first page number that is greater than or equal to startPage.
    public int findFirstPageAtLeast(ArrayList<Integer> pages,
                                    int startPage) {

        int low = 0;
        int high = pages.size() - 1;

        // Stores the position of the possible answer.
        int answer = -1;

        // Performs binary search on the sorted page list.
        while (low <= high) {

            int mid = (low + high) / 2;

            if (pages.get(mid) >= startPage) {

                // Stores the possible answer and searches the left side.
                answer = mid;
                high = mid - 1;

            } else {

                // Searches the right side if the page is too small.
                low = mid + 1;
            }
        }

        return answer;
    }


    // ================= PAGE RANGE SEARCH =================

    // Checks whether a word exists between the given page numbers.
    public boolean searchInPageRange(String word,
                                     int startPage, int endPage) {

        // Validates the search input and page range.
        if (word == null || startPage > endPage) {
            return false;
        }

        word = word.trim().toLowerCase();

        if (word.isEmpty()) {
            return false;
        }

        // Retrieves the stored page list directly from the index.
        ArrayList<Integer> pages =
                (ArrayList<Integer>) index.get(word);

        // Returns false if the word does not exist in the index.
        if (pages == null) {
            return false;
        }

        // Uses binary search to find the first possible matching page.
        int pos = findFirstPageAtLeast(pages, startPage);

        // Checks whether that page is within the requested range.
        return pos != -1 && pages.get(pos) <= endPage;
    }


    // ================= RAW SEARCH WITHOUT INDEX =================

    // Searches the original book words without using the inverted index.
    public boolean rawSearchInPageRange(ArrayList<String> book,
                                        String word,
                                        int startPage, int endPage) {

        // Validates the search input and page range.
        if (word == null || startPage > endPage) {
            return false;
        }

        word = word.trim().toLowerCase();

        if (word.isEmpty()) {
            return false;
        }

        // Converts page numbers into starting and ending word positions.
        int start = Math.max(0, (startPage - 1) * WORDS_PER_PAGE);
        int end = Math.min(book.size(), endPage * WORDS_PER_PAGE);

        // Scans the words within the requested page range.
        for (int i = start; i < end; i++) {

            // Returns true as soon as the word is found.
            if (book.get(i).equals(word)) {
                return true;
            }
        }

        // Returns false if the word is not found in the range.
        return false;
    }
}
